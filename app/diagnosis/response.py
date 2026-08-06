"""
diagnosis/response.py
=====================
Standardised response models returned by the DiagnosisOrchestrator.

Two possible payloads (matches the Phase 6 spec):

  QUESTION_REQUIRED  — more information is needed; a follow-up question
                       is surfaced to the patient.

  DIAGNOSIS_READY    — confidence threshold reached; a differential
                       diagnosis is returned.

Both are produced via the two factory class-methods so no raw dict
construction leaks into the orchestrator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DiagnosisResponse:
    """
    Unified response object for the orchestrator.

    Attributes
    ----------
    status : str
        Either ``"QUESTION_REQUIRED"`` or ``"DIAGNOSIS_READY"``.

    question : Optional[str]
        Human-readable clinical question when status is QUESTION_REQUIRED.

    symptom : Optional[str]
        Canonical symptom name being asked about (used internally by
        the orchestrator to update PatientSession after the answer).

    confidence : float
        Confidence of the top-ranked disease (0–100).

    diagnosis : Optional[str]
        Final disease name when status is DIAGNOSIS_READY.

    top_diseases : list[str]
        Up to 3 top candidate disease names for UI display.

    diseases_supported : list[str]
        Diseases that would be *supported* if the patient confirms the
        symptom in the current question.

    diseases_rejected : list[str]
        Diseases that would be *rejected* if the patient confirms the
        symptom in the current question.
    """

    status: str
    confidence: float

    question: Optional[str] = None
    symptom: Optional[str] = None
    diagnosis: Optional[str] = None

    top_diseases: List[str] = field(default_factory=list)
    diseases_supported: List[str] = field(default_factory=list)
    diseases_rejected: List[str] = field(default_factory=list)

    # ─────────────────────────────────────────────────────────────────────
    # Factory helpers
    # ─────────────────────────────────────────────────────────────────────

    @classmethod
    def question_required(
        cls,
        question: str,
        symptom: str,
        confidence: float,
        top_diseases: Optional[List[str]] = None,
        diseases_supported: Optional[List[str]] = None,
        diseases_rejected: Optional[List[str]] = None,
    ) -> "DiagnosisResponse":
        """Build a QUESTION_REQUIRED response."""
        return cls(
            status="QUESTION_REQUIRED",
            question=question,
            symptom=symptom,
            confidence=round(confidence, 1),
            top_diseases=top_diseases or [],
            diseases_supported=diseases_supported or [],
            diseases_rejected=diseases_rejected or [],
        )

    @classmethod
    def diagnosis_ready(
        cls,
        diagnosis: str,
        confidence: float,
        top_diseases: Optional[List[str]] = None,
    ) -> "DiagnosisResponse":
        """Build a DIAGNOSIS_READY response."""
        return cls(
            status="DIAGNOSIS_READY",
            diagnosis=diagnosis,
            confidence=round(confidence, 1),
            top_diseases=top_diseases or [],
        )

    # ─────────────────────────────────────────────────────────────────────
    # Serialisation
    # ─────────────────────────────────────────────────────────────────────

    def to_dict(self) -> Dict[str, Any]:
        """Return a clean JSON-serialisable dict (None fields omitted)."""
        base: Dict[str, Any] = {
            "status": self.status,
            "confidence": self.confidence,
            "topDiseases": self.top_diseases,
        }

        if self.status == "QUESTION_REQUIRED":
            base["question"] = self.question
            base["symptom"] = self.symptom
            if self.diseases_supported:
                base["diseasesSupported"] = self.diseases_supported
            if self.diseases_rejected:
                base["diseasesRejected"] = self.diseases_rejected

        elif self.status == "DIAGNOSIS_READY":
            base["diagnosis"] = self.diagnosis

        return base

    def __repr__(self) -> str:
        return (
            f"DiagnosisResponse(\n"
            f"  status     = {self.status!r}\n"
            f"  confidence = {self.confidence}\n"
            f"  question   = {self.question!r}\n"
            f"  symptom    = {self.symptom!r}\n"
            f"  diagnosis  = {self.diagnosis!r}\n"
            f"  topDiseases= {self.top_diseases}\n"
            f")"
        )
