
import sys
from pathlib import Path

# Add project root (medgraph-ai) to Python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.graph.connection import Neo4jConnection

db = Neo4jConnection(
    uri="bolt://localhost:7687",
    username="neo4j",
    password="Ak08@112005"
)

query = """
MATCH (s:Symptom)
RETURN s.name AS symptom
ORDER BY symptom
"""

results = db.execute_query(query)

symptoms = [r["symptom"] for r in results]

print(f"Total Symptoms: {len(symptoms)}")

for s in symptoms[:20]:
    print(s)

db.close()