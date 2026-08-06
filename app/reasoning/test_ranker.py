from reasoning.ranker import DiseaseRanker
from reasoning.confidence import ConfidenceCalculator
from reasoning.differential import DifferentialDiagnosis
from graph.retriever import GraphRetriever
from graph.connection import Neo4jConnection

db = Neo4jConnection(uri='bolt://localhost:7687', username='neo4j', password='Ak08@112005')
retriever = GraphRetriever(db)
ranker    = DiseaseRanker()
calculator = ConfidenceCalculator()
diff       = DifferentialDiagnosis()


def run_scenario(label, symptoms):
    print(f'{"=" * 70}')
    print(f'Scenario : {label}')
    print(f'Symptoms : {symptoms}')
    print(f'{"=" * 70}')

    candidates = retriever.get_candidate_diseases(symptoms)
    print(f'Retrieved: {len(candidates)} candidate diseases')
    print()

    ranked = ranker.rank(candidates)
    top5   = diff.get_top_candidates(ranked, top_k=5)

    print('Top 5 Differential Diagnosis:')
    print(f'  {"#":<3} {"Disease":<45} {"score":>6}  {"cov%":>6}  {"smCov":>7}  {"conf%":>7}  {"total_s":>7}')
    print(f'  {"-" * 90}')
    for i, r in enumerate(top5, 1):
        print(
            f"  #{i:<2} {r['disease']:<45} "
            f"{r['score']:>6}  "
            f"{r['coverage']:>5}%  "
            f"{r['smoothedCoverage']:>7}  "
            f"{r['confidence']:>6}%  "
            f"{r.get('totalSymptoms', '?'):>7}"
        )
    print()


# --- Scenario 1: Respiratory ---
run_scenario('Respiratory', ['Fever', 'Cough', 'Dyspnea'])

# --- Scenario 2: Cardiac ---
run_scenario('Cardiac', ['Chest Pain', 'Dyspnea'])

# --- Scenario 3: Gastrointestinal ---
run_scenario('Gastrointestinal', ['Abdominal Pain', 'Vomiting'])

# --- Scenario 4: Neurological ---
run_scenario('Neurological', ['Headache', 'Fever', 'Neck Stiffness'])

db.close()
