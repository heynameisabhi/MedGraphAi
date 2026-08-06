"""
diagnosis/state.py
==================
DiagnosisState — the single, authoritative record of one consultation session.

All fields are set and read exclusively by the Orchestrator; no business logic
lives here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set


@dataclass
class DiagnosisState:
    """
    Captures the complete snapshot of an ongoing patient consultation.

    Attributes
    ----------
    raw_input : str
        The most recent free-text string entered by the patient.

    extracted_entities : list[dict]
        Raw NLP entities returned by SymptomExtractor
        (e.g. [{"text": "fever", "label": "SYMPTOM"}, …]).

    normalized_symptoms : list[str]
        Canonical symptom names after SymptomNormalizer, ready for graph
        queries (e.g. ["Fever", "Cough"]).

    confirmed_symptoms : set[str]
        Symptoms the patient has explicitly confirmed (initial + follow-up
        answers).

    denied_symptoms : set[str]
        Symptoms the patient has explicitly denied.

    candidate_diseases : list[dict]
        Raw rows returned by GraphRetriever.get_candidate_diseases().

    ranked_diseases : list[dict]
        Output of DiseaseRanker.rank() — sorted by composite score,
        with 'confidence' field attached.

    asked_questions : set[str]
        Symptom names for which a clarifying question has already been
        asked (mirrors PatientSession.asked so the orchestrator owns the
        full state in one place).

    current_question : Optional[str]
        The symptom name of the question currently pending a patient
        answer (None when no question is in-flight).

    top_confidence : float
        Confidence value of the top-ranked disease after the most recent
        ranking pass (0-100).

    is_ready : bool
        True when the orchestrator has determined that confidence is high
        enough to surface a final diagnosis.

    turn_count : int
        Number of complete consultation turns so far.
    """

    # ── Free-text input ───────────────────────────────────────────────────
    raw_input: str = ""

    # ── NLP outputs ───────────────────────────────────────────────────────
    extracted_entities: List[Dict[str, Any]] = field(default_factory=list)
    normalized_symptoms: List[str] = field(default_factory=list)

    # ── Patient symptom confirmation / denial ─────────────────────────────
    confirmed_symptoms: Set[str] = field(default_factory=set)
    denied_symptoms: Set[str] = field(default_factory=set)

    # ── Graph + ranking outputs ───────────────────────────────────────────
    candidate_diseases: List[Dict[str, Any]] = field(default_factory=list)
    ranked_diseases: List[Dict[str, Any]] = field(default_factory=list)

    # ── Question tracking ─────────────────────────────────────────────────
    asked_questions: Set[str] = field(default_factory=set)
    current_question: Optional[str] = None

    # ── Diagnosis readiness ───────────────────────────────────────────────
    top_confidence: float = 0.0
    is_ready: bool = False

    # ── Meta ──────────────────────────────────────────────────────────────
    turn_count: int = 0

    # ─────────────────────────────────────────────────────────────────────
    # Convenience helpers
    # ─────────────────────────────────────────────────────────────────────

    def all_known_symptoms(self) -> Set[str]:
        """Union of confirmed + denied symptoms — everything the patient has told us."""
        return self.confirmed_symptoms | self.denied_symptoms

    def top_disease(self) -> Optional[str]:
        """Name of the highest-ranked disease, or None if no ranking exists."""
        if self.ranked_diseases:
            return self.ranked_diseases[0].get("disease")
        return None

    def top_disease_names(self, n: int = 3) -> List[str]:
        """Names of the top-n ranked diseases."""
        return [d.get("disease", "") for d in self.ranked_diseases[:n]]

    def reset(self) -> None:
        """Clear all fields — used to start a brand-new consultation."""
        self.__init__()  # type: ignore[misc]
