from graph.connection import Neo4jConnection
from graph.retriever import GraphRetriever
from reasoning.ranker import DiseaseRanker
from reasoning.confidence import ConfidenceCalculator
from reasoning.differential import DifferentialDiagnosis
from reasoning.patient_session import PatientSession
from reasoning.question_engine import QuestionEngine


def run_pipeline(symptoms, session):
    """Retrieve and rank diseases, return top-5 differential."""
    candidates = retriever.get_candidate_diseases(symptoms)
    ranked = ranker.rank(candidates)
    ranked = calculator.calculate(ranked)
    return diff.get_top_candidates(ranked, top_k=5)


def print_top5(top5):
    for i, r in enumerate(top5, 1):
        print("  #" + str(i) + "  " + r["disease"].ljust(42) + " confidence=" + str(r["confidence"]) + "%")


def print_question(q):
    if not q:
        print("  No question generated.")
        return
    print('SYSTEM asks: "' + q.question + '"')
    print("  Symptom      : " + q.symptom)
    print("  Info score   : " + str(q.score))
    print("  Supported by : " + str(q.diseases_supported))
    print("  Rejected by  : " + str(q.diseases_rejected))


# ── Setup ──────────────────────────────────────────────────
db = Neo4jConnection(uri="bolt://localhost:7687", username="neo4j", password="Ak08@112005")
retriever = GraphRetriever(db)
ranker = DiseaseRanker()
calculator = ConfidenceCalculator()
diff = DifferentialDiagnosis()
engine = QuestionEngine(retriever, top_k=5)

print("=" * 65)
print("MedGraphAI -- Phase 5: Dynamic Question Engine Test")
print("=" * 65)

# ── Round 0: Patient presents initial symptoms ─────────────
print()
print('PATIENT: "I have fever, cough, and shortness of breath."')
print()

session = PatientSession()
symptoms = ["Fever", "Cough", "Dyspnea"]
for s in symptoms:
    session.confirm(s)

top5 = run_pipeline(symptoms, session)
print("Top 5 after initial symptoms:")
print_top5(top5)

print()
question1 = engine.get_next_question(top5, session)
print_question(question1)

# ── Round 1: Patient answers YES ───────────────────────────
print()
if question1:
    print('PATIENT: "Yes" to "' + question1.question + '"')
    session.confirm(question1.symptom)
    symptoms.append(question1.symptom)

    top5 = run_pipeline(symptoms, session)
    print()
    print("Top 5 after Round 1 (patient confirmed: " + question1.symptom + "):")
    print_top5(top5)

    print()
    question2 = engine.get_next_question(top5, session)
    print_question(question2)
else:
    question2 = None

# ── Round 2: Patient answers NO ────────────────────────────
print()
if question2:
    print('PATIENT: "No" to "' + question2.question + '"')
    session.deny(question2.symptom)

    top5 = run_pipeline(symptoms, session)
    print()
    print("Top 5 after Round 2 (patient denied: " + question2.symptom + "):")
    print_top5(top5)

    print()
    question3 = engine.get_next_question(top5, session)
    print_question(question3)

# ── Session state ──────────────────────────────────────────
print()
print("Session state:")
print("  Confirmed : " + str(sorted(session.confirmed)))
print("  Denied    : " + str(sorted(session.denied)))
print("  Asked     : " + str(sorted(session.asked)))

db.close()
