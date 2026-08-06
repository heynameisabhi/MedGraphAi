# MedGraphAI -- Phase 4: Medical Reasoning

## Goal

The Knowledge Graph retrieves evidence. The Medical Reasoning layer
analyzes that evidence and determines which diseases are most likely.

## Input

``` python
[
    {
        "disease": "COVID-19",
        "matchedSymptoms": ["Fever", "Cough"],
        "matchedCount": 2,
        "totalWeight": 134.5,
        "pubmedScore": 56
    }
]
```

## Output

``` python
[
    {
        "disease": "COVID-19",
        "confidence": 0.91
    }
]
```

------------------------------------------------------------------------

## Folder Structure

``` text
app/
├── graph/
├── nlp/
├── llm/
├── reasoning/
│   ├── ranker.py
│   ├── confidence.py
│   ├── differential.py
│   └── test_ranker.py
└── main.py
```

------------------------------------------------------------------------

## Step 1 -- Disease Ranker

Formula:

``` text
Score =
(totalWeight × 0.6)
+
(pubmedScore × 0.3)
+
(matchedCount × 10)
```

### ranker.py

``` python
class DiseaseRanker:

    WEIGHT_FACTOR = 0.6
    PUBMED_FACTOR = 0.3
    MATCH_FACTOR = 10

    def rank(self, candidate_diseases):
        ranked = []

        for disease in candidate_diseases:
            weight = disease.get("totalWeight", 0)
            pubmed = disease.get("pubmedScore", 0)
            matched = disease.get("matchedCount", 0)

            score = (
                weight * self.WEIGHT_FACTOR +
                pubmed * self.PUBMED_FACTOR +
                matched * self.MATCH_FACTOR
            )

            disease["score"] = round(score, 2)
            ranked.append(disease)

        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked
```

------------------------------------------------------------------------

## Step 2 -- Confidence Calculator

``` python
class ConfidenceCalculator:

    def calculate(self, ranked):
        if not ranked:
            return ranked

        max_score = ranked[0]["score"]

        for disease in ranked:
            disease["confidence"] = round(
                (disease["score"] / max_score) * 100,
                2
            )

        return ranked
```

------------------------------------------------------------------------

## Step 3 -- Differential Diagnosis

``` python
class DifferentialDiagnosis:

    def get_top_candidates(self, ranked, top_k=5):
        return ranked[:top_k]
```

------------------------------------------------------------------------

## Step 4 -- Test

Create `test_ranker.py` to verify:

-   Disease ranking
-   Confidence calculation
-   Top candidate selection

------------------------------------------------------------------------

## Pipeline After Phase 4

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
Retrieve Candidate Diseases
      │
      ▼
Rank Diseases
      │
      ▼
Calculate Confidence
      │
      ▼
Generate Differential Diagnosis
```

------------------------------------------------------------------------

## Completion Criteria

-   Disease ranking implemented
-   Confidence calculated
-   Top candidates selected
-   `test_ranker.py` runs successfully
-   Ready for Phase 5 (Question Engine)
