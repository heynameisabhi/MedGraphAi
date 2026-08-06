from connection import Neo4jConnection

db = Neo4jConnection()

query = """
MATCH (s:Symptom)
RETURN s.name AS symptom
ORDER BY symptom
"""

results = db.execute_query(query)

print(f"Total Symptoms: {len(results)}")

symptoms = [row["symptom"] for row in results]

print(symptoms[:20])  # Print first 20 symptoms

db.close()