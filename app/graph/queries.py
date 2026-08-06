# Candidate Disease Retrieval

GET_CANDIDATE_DISEASES = """
MATCH (d:Disease)-[r:HAS_SYMPTOM]->(s:Symptom)

WHERE s.name IN $symptoms
AND NOT d.name IN $symptoms

WITH
d,
collect(s.name) AS matchedSymptoms,
count(s) AS matchedCount,
sum(r.`TFIDF score`) AS totalWeight,
sum(r.`PubMed occurrence`) AS pubmedScore

MATCH (d)-[:HAS_SYMPTOM]->(allSymptoms:Symptom)

RETURN

d.name AS disease,

matchedSymptoms,

matchedCount,

count(allSymptoms) AS totalSymptoms,

totalWeight,

pubmedScore

ORDER BY totalWeight DESC
"""


# Disease Context Retrieval

GET_DISEASE_CONTEXT = """
MATCH (d:Disease {name:$disease})

OPTIONAL MATCH (d)-[:HAS_SYMPTOM]->(s)

OPTIONAL MATCH (d)-[:TREATED_BY]->(dr)

OPTIONAL MATCH (d)-[:REQUIRES_TEST]->(t)

OPTIONAL MATCH (d)-[:HAS_RISK_FACTOR]->(r)

OPTIONAL MATCH (d)-[:CAN_LEAD_TO]->(c)

RETURN

d.name AS disease,

collect(DISTINCT s.name) AS symptoms,

collect(DISTINCT dr.name) AS drugs,

collect(DISTINCT t.name) AS tests,

collect(DISTINCT r.name) AS risks,

collect(DISTINCT c.name) AS complications
"""


# All Symptom Names (for normaliser vocabulary)

GET_ALL_SYMPTOMS = """
MATCH (s:Symptom)
RETURN s.name AS name
ORDER BY s.name
"""