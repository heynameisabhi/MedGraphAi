from graph.retriever import GraphRetriever
from graph.connection import Neo4jConnection

db = Neo4jConnection(
    uri="bolt://localhost:7687",
    username="neo4j",
    password="Ak08@112005"
)

retriever = GraphRetriever(db)

result = retriever.get_candidate_diseases(
    [
        "Fever",
        "Dyspnea"
    ]
)

for disease in result:
    print(disease)

db.close()