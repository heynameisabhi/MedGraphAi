# MedGraphAI -- Phase 3: Knowledge Graph Retrieval

## Objective

The goal of **Phase 3** is **not** to diagnose the patient.

The purpose of this phase is:

> Given a list of normalized symptoms, retrieve all possible diseases
> from Neo4j along with the evidence required for later ranking.

Think of this module as a search engine over the medical knowledge
graph.

------------------------------------------------------------------------

## Architecture Position

``` text
Patient Input
      │
      ▼
Extract Symptoms
      │
      ▼
Normalize Symptoms
      │
      ▼
Retrieve Diseases   ← Current Phase
      │
      ▼
Rank
      │
      ▼
Choose Question
      │
      ▼
Retrieve Context
      │
      ▼
BioGPT
      │
      ▼
Diagnosis
```

------------------------------------------------------------------------

## Input

``` python
[
    "Fever",
    "Cough",
    "Dyspnea"
]
```

------------------------------------------------------------------------

## Expected Output

``` python
[
    {
        "disease": "COVID-19",
        "matchedSymptoms": ["Fever","Cough","Dyspnea"],
        "matchedCount": 3,
        "totalWeight": 182.34,
        "pubmedScore": 95
    }
]
```

------------------------------------------------------------------------

## Deliverables

### 1. Retrieve Candidate Diseases

Input:

``` python
["Fever", "Cough"]
```

### 2. Return Retrieval Evidence

For each disease return:

-   Disease Name
-   Matched Symptoms
-   Matched Symptom Count
-   Total Relationship Weight
-   PubMed Evidence Score

Example:

``` python
{
    "disease": "...",
    "matchedSymptoms": [...],
    "matchedCount": 2,
    "totalWeight": 123.5,
    "pubmedScore": 64
}
```

### 3. Test Retrieval

Create:

``` text
test_candidate_retrieval.py
```

Run:

``` bash
python test_candidate_retrieval.py
```

### 4. Keep the Retriever Independent

The retriever should only:

``` text
Symptoms
    │
    ▼
Neo4j
    │
    ▼
Candidate Diseases
```

It should NOT contain:

-   Ranking logic
-   Confidence calculation
-   Dynamic questioning
-   LLM calls
-   FastAPI logic
-   React logic

------------------------------------------------------------------------

## Out of Scope

Do NOT implement:

-   Confidence Scoring
-   Disease Ranking
-   Dynamic Question Selection
-   BioGPT Integration
-   FastAPI
-   React Frontend

------------------------------------------------------------------------

## Definition of Done

``` python
symptoms = ["Fever", "Cough", "Dyspnea"]
result = retriever.get_candidate_diseases(symptoms)
print(result)
```

Expected structure:

``` python
[
    {
        "disease": "...",
        "matchedSymptoms": [...],
        "matchedCount": 3,
        "totalWeight": ...,
        "pubmedScore": ...
    }
]
```

------------------------------------------------------------------------

## Current Blocker

The remaining issue is:

``` text
totalWeight = 0
```

Everything else has been verified:

-   Neo4j connection
-   Knowledge graph import
-   Relationship weights
-   NLP extraction
-   Symptom normalization
-   Disease retrieval

Before moving to Phase 4, fix the retrieval query so that:

-   `totalWeight`
-   `pubmedScore`

are returned correctly.

------------------------------------------------------------------------

## Next Phase

Phase 4 -- Medical Reasoning

-   Disease Ranking
-   Confidence Scoring
-   Differential Diagnosis
-   Dynamic Question Selection
