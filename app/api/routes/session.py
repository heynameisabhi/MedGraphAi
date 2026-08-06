"""
api/routes/session.py
=====================
Session status router for MedGraphAI API v1.
"""

from fastapi import APIRouter, Depends
from api.dependencies import get_orchestrator_for_session
from api.schemas import SessionStatusResponse
from diagnosis.orchestrator import DiagnosisOrchestrator

router = APIRouter(prefix="/session", tags=["Session Management"])


@router.get("/{session_id}", response_model=SessionStatusResponse)
def get_session_status(
    session_id: str,
    orch: DiagnosisOrchestrator = Depends(get_orchestrator_for_session),
):
    """
    Get current consultation session status and confirmed/denied symptoms.
    """
    state = orch.get_state()

    # Standardize confidence to 0.0 - 1.0 float scale
    conf = state.top_confidence
    norm_conf = conf / 100.0 if conf > 1.0 else conf

    # Build question string if current_question is present
    question_text = None
    if state.current_question:
        question_text = f"Do you have {state.current_question.lower()}?"

    return SessionStatusResponse(
        sessionId=session_id,
        currentQuestion=question_text,
        pendingSymptom=state.current_question,
        confirmedSymptoms=list(state.confirmed_symptoms),
        deniedSymptoms=list(state.denied_symptoms),
        topDiseases=state.top_disease_names(5),
        confidence=norm_conf,
        isReady=state.is_ready,
        turnCount=state.turn_count,
    )
