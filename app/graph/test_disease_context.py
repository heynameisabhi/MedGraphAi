from retriever import GraphRetriever
from connection import Neo4jConnection

db = Neo4jConnection(
    uri="bolt://localhost:7687",
    username="neo4j",
    password="Ak08@112005"
)

retriever = GraphRetriever(db)

context = retriever.get_candidate_diseases(["fever","cough"])

print(context)

db.close()
