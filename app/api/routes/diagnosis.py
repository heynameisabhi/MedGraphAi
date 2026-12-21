"""
api/routes/diagnosis.py
=======================
Diagnosis router for MedGraphAI API v1.
Manages diagnostic workflow endpoints (/start, /answer, /report).
"""

import uuid
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status

from api.config import settings
from api.dependencies import get_session_store, get_llm_client, get_orchestrator_for_session
from api.schemas import (
    DiagnosisStartRequest,
    AnswerRequest,
    DiagnosisResponseSchema,
    ReportResponse,
)
from api.session_store import SessionStore
from diagnosis.orchestrator import DiagnosisOrchestrator
from llm.client import LLMClient
from services.emergency_detector import detect_emergency

router = APIRouter(prefix="/diagnosis", tags=["Diagnosis Workflow"])


@router.post("/start", response_model=DiagnosisResponseSchema, status_code=status.HTTP_200_OK)
def start_diagnosis(
    payload: DiagnosisStartRequest,
    session_mgr: SessionStore = Depends(get_session_store),
):
    """
    Start a new diagnostic consultation from free-text patient complaint.
    """
    cleaned_message = payload.message.strip()
    if not cleaned_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message payload cannot be empty."
        )

    # Create new session ID
    session_id = str(uuid.uuid4())

    # Instantiate orchestrator
    try:
        mode = getattr(payload, "mode", "graph") or "graph"
        orch = DiagnosisOrchestrator(
            db_uri=settings.NEO4J_URI,
            db_username=settings.NEO4J_USERNAME,
            db_password=settings.NEO4J_PASSWORD,
            question_mode=mode,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize diagnostic orchestrator: {str(e)}"
        )

    # Store in session manager
    session_mgr.create_session(session_id, orch)

    # Execute orchestrator start
    diag_resp = orch.start(cleaned_message, mode=mode)
    state = orch.get_state()
    emergency = detect_emergency(
        text=cleaned_message,
        symptoms=list(state.confirmed_symptoms),
        diagnoses=diag_resp.top_diseases,
    )

    return DiagnosisResponseSchema(
        status=diag_resp.status,
        sessionId=session_id,
        question=diag_resp.question,
        symptom=diag_resp.symptom,
        diagnosis=diag_resp.diagnosis,
        confidence=diag_resp.confidence,
        topDiseases=diag_resp.top_diseases,
        diseasesSupported=diag_resp.diseases_supported,
        diseasesRejected=diag_resp.diseases_rejected,
        emergencyWarning=emergency,
    )


@router.post("/answer", response_model=DiagnosisResponseSchema, status_code=status.HTTP_200_OK)
def answer_question(
    payload: AnswerRequest,
    session_mgr: SessionStore = Depends(get_session_store),
):
    """
    Submit a Yes/No answer to the current clarifying question.
    """
    orch = session_mgr.get_session(payload.sessionId)
    if not orch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{payload.sessionId}' not found or has expired."
        )

    state = orch.get_state()
    symptom_to_answer = state.current_question

    if not symptom_to_answer:
        # If no explicit current_question is set, check asked questions or return error
        if state.is_ready:
            top_name = state.top_disease() or "Unknown"
            top_list = state.top_disease_names(3)
            emergency = detect_emergency(
                text=state.raw_input or "",
                symptoms=list(state.confirmed_symptoms),
                diagnoses=top_list,
            )
            return DiagnosisResponseSchema(
                status="DIAGNOSIS_READY",
                sessionId=payload.sessionId,
                diagnosis=top_name,
                confidence=state.top_confidence,
                topDiseases=top_list,
                emergencyWarning=emergency,
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending question to answer for this session."
        )

    # Execute orchestrator answer
    mode = getattr(payload, "mode", None)
    diag_resp = orch.answer(symptom=symptom_to_answer, response=payload.answer, mode=mode)
    updated_state = orch.get_state()
    emergency = detect_emergency(
        text=updated_state.raw_input or "",
        symptoms=list(updated_state.confirmed_symptoms),
        diagnoses=diag_resp.top_diseases,
    )

    return DiagnosisResponseSchema(
        status=diag_resp.status,
        sessionId=payload.sessionId,
        question=diag_resp.question,
        symptom=diag_resp.symptom,
        diagnosis=diag_resp.diagnosis,
        confidence=diag_resp.confidence,
        topDiseases=diag_resp.top_diseases,
        diseasesSupported=diag_resp.diseases_supported,
        diseasesRejected=diag_resp.diseases_rejected,
        emergencyWarning=emergency,
    )


@router.get("/report/{session_id}", response_model=ReportResponse)
def get_final_report(
    orch: DiagnosisOrchestrator = Depends(get_orchestrator_for_session),
    llm_service: LLMClient = Depends(get_llm_client),
):
    """
    Generate and retrieve the structured clinical report (via BioMistral) for a consultation session.
    """
    state = orch.get_state()

    # Generate clinical report via LLM Service Layer
    report_obj = llm_service.generate_report(state)

    evidence_dict: Dict[str, Any] = {
        "rawInput": state.raw_input,
        "confirmedSymptoms": list(state.confirmed_symptoms),
        "deniedSymptoms": list(state.denied_symptoms),
        "askedQuestions": list(state.asked_questions),
        "turnCount": state.turn_count,
        "topDiseases": state.top_disease_names(5),
        "rankedCandidates": state.ranked_diseases[:5],
    }

    emergency = detect_emergency(
        text=state.raw_input or "",
        symptoms=list(state.confirmed_symptoms),
        diagnoses=state.top_disease_names(3),
    )

    return ReportResponse(
        status="COMPLETE",
        sessionId=getattr(state, "session_id", "active_session"),
        report=report_obj.to_dict(),
        evidence=evidence_dict,
        emergencyWarning=emergency,
    )
