"""
Smoke test: exercises the orchestrator WITHOUT spaCy.

Instead of calling start() (which invokes the NLP extractor), we directly
call answer() with pre-normalized symptoms — validating that the
graph retrieval, ranking, question engine, state, and response schema
all work correctly end-to-end.

Run from app/:
    python diagnosis/smoke_test_no_nlp.py
"""

from __future__ import annotations
import sys, os, json

_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from graph.connection import Neo4jConnection
from graph.retriever import GraphRetriever
from reasoning.ranker import DiseaseRanker
from reasoning.differential import DifferentialDiagnosis
from reasoning.patient_session import PatientSession
from reasoning.question_engine import QuestionEngine
from diagnosis.state import DiagnosisState
from diagnosis.response import DiagnosisResponse

DB_URI      = "bolt://localhost:7687"
DB_USER     = "neo4j"
DB_PASSWORD = "Ak08@112005"

DIVIDER = "=" * 70

def run(label, symptoms, extra_answers=None):
    print(f"\n{DIVIDER}\nScenario: {label}\nSymptoms: {symptoms}\n{DIVIDER}")

    db        = Neo4jConnection(uri=DB_URI, username=DB_USER, password=DB_PASSWORD)
    retriever = GraphRetriever(db)
    ranker    = DiseaseRanker()
    diff      = DifferentialDiagnosis()
    session   = PatientSession()
    q_engine  = QuestionEngine(retriever, top_k=5)
    state     = DiagnosisState()

    # Simulate confirmed symptoms
    for s in symptoms:
        session.confirm(s)
        state.confirmed_symptoms.add(s)

    # Retrieve + rank
    candidates = retriever.get_candidate_diseases(symptoms)
    ranked     = ranker.rank(candidates)
    state.ranked_diseases = ranked
    state.top_confidence  = ranked[0]["confidence"] if ranked else 0.0

    print(f"Retrieved {len(candidates)} candidates | Top confidence: {state.top_confidence}%")
    print(f"Top disease: {state.top_disease()}")

    # Get next question
    top5 = diff.get_top_candidates(ranked, top_k=5)
    q    = q_engine.get_next_question(top5, session)

    if q:
        resp = DiagnosisResponse.question_required(
            question=q.question,
            symptom=q.symptom,
            confidence=state.top_confidence,
            top_diseases=state.top_disease_names(3),
            diseases_supported=q.diseases_supported,
            diseases_rejected=q.diseases_rejected,
        )
    else:
        resp = DiagnosisResponse.diagnosis_ready(
            diagnosis=state.top_disease() or "Unknown",
            confidence=state.top_confidence,
            top_diseases=state.top_disease_names(3),
        )

    print("\nResponse:")
    print(json.dumps(resp.to_dict(), indent=2))

    # Follow-up simulation
    if extra_answers and q:
        for sym_override, answer in extra_answers:
            sym = sym_override or q.symptom
            if answer:
                session.confirm(sym)
                state.confirmed_symptoms.add(sym)
            else:
                session.deny(sym)
                state.denied_symptoms.add(sym)

            new_candidates = retriever.get_candidate_diseases(list(state.confirmed_symptoms))
            new_ranked     = ranker.rank(new_candidates)
            state.ranked_diseases = new_ranked
            state.top_confidence  = new_ranked[0]["confidence"] if new_ranked else 0.0

            top5 = diff.get_top_candidates(new_ranked, top_k=5)
            q2   = q_engine.get_next_question(top5, session)

            if q2:
                resp2 = DiagnosisResponse.question_required(
                    question=q2.question,
                    symptom=q2.symptom,
                    confidence=state.top_confidence,
                    top_diseases=state.top_disease_names(3),
                )
            else:
                resp2 = DiagnosisResponse.diagnosis_ready(
                    diagnosis=state.top_disease() or "Unknown",
                    confidence=state.top_confidence,
                    top_diseases=state.top_disease_names(3),
                )

            print(f"\nAfter answer({sym!r}, {answer}):")
            print(json.dumps(resp2.to_dict(), indent=2))

    db.close()
    print(f"\nState: confirmed={state.confirmed_symptoms}, denied={state.denied_symptoms}")

run("Respiratory", ["Fever", "Cough"], [(None, True), (None, False)])
run("Neurological", ["Headache", "Fever", "Neck Stiffness"])
run("Cardiac",      ["Chest Pain", "Dyspnea"], [(None, True)])
