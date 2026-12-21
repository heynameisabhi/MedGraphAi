"""
diagnosis/orchestrator.py
=========================
DiagnosisOrchestrator — the central controller of MedGraphAI.

Coordinates the full diagnostic pipeline:

    Patient Input
          │
          ▼
    Extract Symptoms      (NLP: SymptomExtractor)
          │
          ▼
    Normalize Symptoms    (NLP: SymptomNormalizer)
          │
          ▼
    Update Session        (PatientSession.confirm / .deny)
          │
          ▼
    Retrieve Diseases     (GraphRetriever.get_candidate_diseases)
          │
          ▼
    Rank Diseases         (DiseaseRanker.rank)
          │
          ▼
    Confidence Check
          │
     ┌────┴────┐
     │         │
     ▼         ▼
   High       Low
     │         │
     ▼         ▼
  Return    Generate
 Diagnosis  Question   (QuestionEngine.get_next_question)

The orchestrator owns a single DiagnosisState and a single PatientSession
for the lifetime of one consultation.  No business logic from any
sub-module is duplicated here.
"""

from __future__ import annotations

import sys
import os

# ── Import path fix — allows running from app/ directly ──────────────────────
# Ensures sibling packages (nlp, graph, reasoning) are importable.
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from typing import List, Optional

from nlp.normalizer import SymptomNormalizer
from graph.connection import Neo4jConnection
from graph.retriever import GraphRetriever
from reasoning.ranker import DiseaseRanker
from reasoning.differential import DifferentialDiagnosis
from reasoning.patient_session import PatientSession
from reasoning.question_engine import QuestionEngine

from diagnosis.state import DiagnosisState
from diagnosis.response import DiagnosisResponse


# ─────────────────────────────────────────────────────────────────────────────
# Tunable constants
# ─────────────────────────────────────────────────────────────────────────────

#: Confidence (%) above which the orchestrator declares DIAGNOSIS_READY.
CONFIDENCE_THRESHOLD: float = 85.0

#: Maximum follow-up questions to ask before concluding consultation.
MAX_FOLLOW_UP_QUESTIONS: int = 3

#: How many top-ranked diseases the question engine considers.
QUESTION_ENGINE_TOP_K: int = 15

#: How many symptoms to fetch from the graph to populate the normaliser
#: (used as the reference vocabulary for fuzzy matching).
GRAPH_SYMPTOM_FETCH_LIMIT: int = 500


class DiagnosisOrchestrator:
    """
    Central controller of MedGraphAI.

    Parameters
    ----------
    db_uri : str
        Neo4j bolt URI  (default: from environment / ``bolt://localhost:7687``).
    db_username : str
        Neo4j username  (default: from environment / ``neo4j``).
    db_password : str
        Neo4j password  (default: from environment variable ``NEO4J_PASSWORD``).
    confidence_threshold : float
        The confidence % above which a final diagnosis is returned instead
        of another question.  Defaults to :data:`CONFIDENCE_THRESHOLD`.

    Usage
    -----
    ::

        orch = DiagnosisOrchestrator(db_password="secret")
        response = orch.start("I have fever and cough.")
        # → DiagnosisResponse(status='QUESTION_REQUIRED', …)

        response = orch.answer(symptom="Dyspnea", response=True)
        # → DiagnosisResponse(status='DIAGNOSIS_READY', …)

        state = orch.get_state()
    """

    # ─────────────────────────────────────────────────────────────────────
    # Construction / wiring
    # ─────────────────────────────────────────────────────────────────────

    def __init__(
        self,
        db_uri: Optional[str] = None,
        db_username: Optional[str] = None,
        db_password: Optional[str] = None,
        confidence_threshold: float = CONFIDENCE_THRESHOLD,
        question_mode: str = "graph",
    ) -> None:
        self._confidence_threshold = confidence_threshold
        self._question_mode = question_mode

        # Infrastructure
        self._db = Neo4jConnection(
            uri=db_uri,
            username=db_username,
            password=db_password,
        )

        # Sub-modules
        self._retriever = GraphRetriever(self._db)
        self._ranker = DiseaseRanker()
        self._differential = DifferentialDiagnosis()
        self._question_engine = QuestionEngine(
            self._retriever, top_k=QUESTION_ENGINE_TOP_K
        )

        # NLP (lazy-initialised on first use to avoid spaCy loading delay)
        self._extractor: Optional[SymptomExtractor] = None
        self._normalizer: Optional[SymptomNormalizer] = None

        # Consultation state
        self._state = DiagnosisState()
        self._session = PatientSession()

    # ─────────────────────────────────────────────────────────────────────
    # Internal: lazy NLP bootstrap
    # ─────────────────────────────────────────────────────────────────────

    def _get_extractor(self) -> "SymptomExtractor":
        if self._extractor is None:
            from nlp.extractor import SymptomExtractor  # lazy: avoids spaCy at import
            self._extractor = SymptomExtractor()
        return self._extractor

    def _get_normalizer(self) -> SymptomNormalizer:
        """
        Build the normaliser with the graph's full symptom vocabulary so
        fuzzy matching works against real Neo4j symptom names.
        """
        if self._normalizer is None:
            from graph.queries import GET_ALL_SYMPTOMS
            try:
                rows = self._db.execute_query(GET_ALL_SYMPTOMS)
                graph_symptoms = [r["name"] for r in rows if r.get("name")]
            except Exception:
                # Fall back to empty list — fuzzy matching will be skipped
                graph_symptoms = []
            self._normalizer = SymptomNormalizer(graph_symptoms)
        return self._normalizer

    # ─────────────────────────────────────────────────────────────────────
    # Internal: diagnostic pipeline
    # ─────────────────────────────────────────────────────────────────────

    def _extract_and_normalize(self, text: str) -> List[str]:
        """Run NLP extraction + normalisation on free text.

        Returns canonical symptom names ready for graph queries.
        Duplicate entity texts are collapsed before normalisation so the
        normaliser never sees the same raw term twice.
        """
        extractor = self._get_extractor()
        normalizer = self._get_normalizer()

        entities = extractor.extract(text)
        self._state.extracted_entities = entities

        # Deduplicate raw terms (case-insensitive, preserve first-seen order)
        seen: set = set()
        raw_terms: List[str] = []
        for e in entities:
            key = e["text"].lower()
            if key not in seen:
                seen.add(key)
                raw_terms.append(e["text"])

        canonical = normalizer.normalize(raw_terms)
        return canonical

    def _retrieve_and_rank(self, symptoms: List[str]):
        """Query the graph and rank candidate diseases.

        Updates state.candidate_diseases, state.ranked_diseases, and
        state.top_confidence in place.
        """
        if not symptoms:
            self._state.candidate_diseases = []
            self._state.ranked_diseases = []
            self._state.top_confidence = 0.0
            return

        candidates = self._retriever.get_candidate_diseases(symptoms)
        self._state.candidate_diseases = candidates

        ranked = self._ranker.rank(candidates)
        self._state.ranked_diseases = ranked

        if ranked:
            top_score = ranked[0].get("score", 0.0)
            runner_up_score = ranked[1].get("score", 0.0) if len(ranked) > 1 else 0.0

            # Calculate margin between #1 candidate and #2 candidate
            margin = max(0.0, top_score - runner_up_score)
            margin_ratio = (margin / top_score) if top_score > 0 else 0.0
            followup_count = len(self._state.asked_questions)

            # Progressive Diagnostic Confidence (0 - 100%)
            # Combines candidate score (45%), separation margin (35%), and follow-up questions answered (10% per question)
            diag_conf = (top_score * 45.0) + (margin_ratio * 35.0) + (followup_count * 10.0)
            self._state.top_confidence = round(min(99.0, max(0.0, diag_conf)), 2)
        else:
            self._state.top_confidence = 0.0

    def _decide(self) -> DiagnosisResponse:
        """Apply the confidence & max questions check and return the appropriate response."""
        top_diseases = self._state.top_disease_names(n=3)
        confidence = self._state.top_confidence
        followup_count = len(self._state.asked_questions)

        # ── DIAGNOSIS_READY ───────────────────────────────────────────────
        if confidence >= self._confidence_threshold or followup_count >= MAX_FOLLOW_UP_QUESTIONS:
            self._state.is_ready = True
            top_name = self._state.top_disease() or "Unknown"
            return DiagnosisResponse.diagnosis_ready(
                diagnosis=top_name,
                confidence=confidence,
                top_diseases=top_diseases,
            )

        # ── QUESTION_REQUIRED — ask the next discriminating question ──────
        top_ranked = self._differential.get_top_candidates(
            self._state.ranked_diseases, top_k=QUESTION_ENGINE_TOP_K
        )
        q = self._question_engine.get_next_question(top_ranked, self._session, mode=self._question_mode)

        if q is None:
            # No more questions can be generated — surface best guess
            self._state.is_ready = True
            top_name = self._state.top_disease() or "Unknown"
            return DiagnosisResponse.diagnosis_ready(
                diagnosis=top_name,
                confidence=confidence,
                top_diseases=top_diseases,
            )

        # Record this question in both session (symptom + wording) and state
        if hasattr(self._session, "mark_asked"):
            self._session.mark_asked(q.symptom, q.question)
        else:
            self._session.asked.add(q.symptom)
        self._state.asked_questions.add(q.symptom)
        self._state.current_question = q.symptom

        return DiagnosisResponse.question_required(
            question=q.question,
            symptom=q.symptom,
            confidence=confidence,
            top_diseases=top_diseases,
            diseases_supported=q.diseases_supported,
            diseases_rejected=q.diseases_rejected,
        )

    # ─────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────

    def start(self, patient_input: str, mode: Optional[str] = None) -> DiagnosisResponse:
        """
        Begin a new consultation from initial free-text patient input.

        Parameters
        ----------
        patient_input : str
            E.g. ``"I have fever and cough."``
        mode : str, optional
            Question generation mode ("graph" or "biomistral").

        Returns
        -------
        DiagnosisResponse
            Either QUESTION_REQUIRED or DIAGNOSIS_READY.
        """
        if mode:
            self._question_mode = mode

        # Reset for a fresh consultation
        self._state.reset()
        self._session = PatientSession()

        self._state.raw_input = patient_input
        self._state.turn_count += 1

        # 1. Extract + Normalize
        normalized = self._extract_and_normalize(patient_input)
        self._state.normalized_symptoms = normalized

        # 2. Mark all extracted symptoms as confirmed in the session
        for symptom in normalized:
            self._session.confirm(symptom)
            self._state.confirmed_symptoms.add(symptom)

        # 3. Retrieve + Rank (use confirmed set as symptom list)
        all_confirmed = list(self._state.confirmed_symptoms)
        self._retrieve_and_rank(all_confirmed)

        # 4. Decide
        return self._decide()

    def answer(self, symptom: str, response: bool, mode: Optional[str] = None) -> DiagnosisResponse:
        """
        Record the patient's yes/no answer to a follow-up question and
        continue the diagnostic loop.

        Parameters
        ----------
        symptom : str
            The canonical symptom name that was asked about
            (as returned in ``DiagnosisResponse.symptom``).
        response : bool
            ``True`` — patient confirms the symptom.
            ``False`` — patient denies the symptom.
        mode : str, optional
            Question generation mode ("graph" or "biomistral").

        Returns
        -------
        DiagnosisResponse
            Either QUESTION_REQUIRED or DIAGNOSIS_READY.
        """
        if mode:
            self._question_mode = mode

        self._state.turn_count += 1
        self._state.current_question = None

        if response:
            self._session.confirm(symptom)
            self._state.confirmed_symptoms.add(symptom)
        else:
            self._session.deny(symptom)
            self._state.denied_symptoms.add(symptom)

        # Re-rank with the updated confirmed symptom set
        all_confirmed = list(self._state.confirmed_symptoms)
        self._retrieve_and_rank(all_confirmed)

        return self._decide()

    def get_state(self) -> DiagnosisState:
        """Return a reference to the current DiagnosisState snapshot.

        This is the single source of truth exposed to the frontend.
        Do not mutate the returned object directly.
        """
        return self._state

    def reset(self) -> None:
        """Fully reset the orchestrator for a new patient consultation."""
        self._state.reset()
        self._session = PatientSession()

    def close(self) -> None:
        """Release the Neo4j database connection."""
        self._db.close()
