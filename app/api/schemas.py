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


class AnswerRequest(BaseModel):
    sessionId: str = Field(..., description="Unique consultation session ID")
    answer: bool = Field(..., description="True for 'Yes' (confirm symptom), False for 'No' (deny symptom)")


# ── Response Models ────────────────────────────────────────────────────────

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
