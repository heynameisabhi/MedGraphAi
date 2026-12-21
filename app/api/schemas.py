"""
api/schemas.py
==============
Pydantic Request and Response Models for MedGraphAI API v1.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ── Request Models ─────────────────────────────────────────────────────────

class DiagnosisStartRequest(BaseModel):
    message: str = Field(..., description="Free-text patient complaint (e.g. 'I have fever and cough')")
    mode: Optional[str] = Field("graph", description="Questioning mode ('graph' for Graph RAG or 'biomistral' for BioMistral questioning)")


class AnswerRequest(BaseModel):
    sessionId: str = Field(..., description="Unique consultation session ID")
    answer: bool = Field(..., description="True for 'Yes' (confirm symptom), False for 'No' (deny symptom)")
    mode: Optional[str] = Field(None, description="Optional questioning mode override ('graph' or 'biomistral')")


# ── Response Models ────────────────────────────────────────────────────────

class EmergencyWarning(BaseModel):
    is_emergency: bool = True
    severity: str = Field(..., description="'critical' or 'urgent'")
    title: str
    message: str
    action: str
    matched_indicators: List[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str = "healthy"


class DiagnosisResponseSchema(BaseModel):
    status: str = Field(..., description="'QUESTION_REQUIRED' or 'DIAGNOSIS_READY'")
    sessionId: str = Field(..., description="Unique session ID")
    question: Optional[str] = Field(None, description="Clinical question to ask patient")
    symptom: Optional[str] = Field(None, description="Symptom name being asked about")
    diagnosis: Optional[str] = Field(None, description="Final diagnosis name if ready")
    confidence: float = Field(0.0, description="Normalized confidence score (0.0 to 1.0)")
    topDiseases: List[str] = Field(default_factory=list, description="Top candidate disease names")
    diseasesSupported: Optional[List[str]] = Field(None, description="Diseases supported if answer is yes")
    diseasesRejected: Optional[List[str]] = Field(None, description="Diseases rejected if answer is yes")
    emergencyWarning: Optional[EmergencyWarning] = Field(None, description="Red-flag emergency warning if detected")


class SessionStatusResponse(BaseModel):
    sessionId: str
    currentQuestion: Optional[str] = None
    pendingSymptom: Optional[str] = None
    confirmedSymptoms: List[str] = Field(default_factory=list)
    deniedSymptoms: List[str] = Field(default_factory=list)
    topDiseases: List[str] = Field(default_factory=list)
    confidence: float = 0.0
    isReady: bool = False
    turnCount: int = 0


class ReportResponse(BaseModel):
    status: str = "COMPLETE"
    sessionId: str
    report: Dict[str, Any] = Field(..., description="Structured ClinicalReport dictionary")
    evidence: Dict[str, Any] = Field(..., description="Graph evidence, confirmed/denied symptoms, and candidate rankings")
    emergencyWarning: Optional[EmergencyWarning] = Field(None, description="Red-flag emergency warning if detected")


# ── Naive RAG Models ───────────────────────────────────────────────────────

class RAGCompareRequest(BaseModel):
    query: str = Field(..., description="Free-text medical question to run through both pipelines")


class RetrievedChunk(BaseModel):
    patient_id: str = Field(..., description="MIMIC-IV patient identifier")
    chunk_id: int = Field(..., description="Chunk index within the patient document")
    source: str = Field(..., description="Source filename")
    score: float = Field(..., description="Similarity score (0–1, higher is more similar)")
    text_preview: str = Field(..., description="First 300 characters of the retrieved chunk")


class RAGCompareResponse(BaseModel):
    query: str
    direct_response: str = Field(..., description="BioMistral response with no retrieved context")
    direct_duration_s: float = Field(..., description="Wall-clock seconds for direct pipeline")
    rag_response: str = Field(..., description="BioMistral response augmented with retrieved patient history")
    rag_duration_s: float = Field(..., description="Wall-clock seconds for Naive RAG pipeline")
    retrieved_context: List[RetrievedChunk] = Field(
        default_factory=list,
        description="Top-K patient history chunks retrieved by FAISS",
    )
    emergencyWarning: Optional[EmergencyWarning] = Field(None, description="Red-flag emergency warning if detected")


class RAGStatusResponse(BaseModel):
    ready: bool = Field(..., description="True if the FAISS index and metadata are available")
    message: str
    index_path: str
    metadata_path: str
