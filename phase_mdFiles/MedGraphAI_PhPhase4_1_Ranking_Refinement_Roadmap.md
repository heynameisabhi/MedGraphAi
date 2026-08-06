# MedGraphAI -- Phase 4.1 Roadmap (Ranking Refinement)

## Objective

Phase 4 (Medical Reasoning V1) is complete.

The current ranking engine successfully retrieves and ranks diseases,
but the ranking is not yet clinically realistic because it relies mainly
on raw TF-IDF, PubMed scores, and matched symptom counts.

The goal of Phase 4.1 is to improve the ranking quality **without
changing the overall architecture**.

------------------------------------------------------------------------

# Current Architecture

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
Medical Reasoning
      │
      ▼
Question Engine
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

The architecture remains unchanged.

------------------------------------------------------------------------

# Why Refine the Ranker?

Current ranking works technically, but generic diseases such as:

-   Lung Diseases
-   Bacterial Infections
-   Heart Failure

may appear above more clinically relevant diagnoses because the current
score favors large TF-IDF sums.

The next step is to improve the **quality of ranking**, not redesign the
architecture.

------------------------------------------------------------------------

# Task 1 -- Extend the Retrieval Query

Update the Neo4j retrieval query so that each disease also returns:

``` python
{
    "totalSymptoms": ...
}
```

This value represents the total number of HAS_SYMPTOM relationships for
that disease.

This enables calculation of symptom coverage.

------------------------------------------------------------------------

# Task 2 -- Calculate Coverage

Coverage should be calculated as:

``` text
Coverage = matchedCount / totalSymptoms
```

Example:

COVID-19

Matched Symptoms = 3

Total Symptoms = 8

Coverage = 37.5%

Coverage is a stronger indicator than raw matched count because it
measures how well the patient's symptoms explain the disease.

------------------------------------------------------------------------

# Task 3 -- Improve the Ranking Formula

Replace the current formula with a normalized scoring approach.

Suggested Version 2:

``` text
Score =
(Normalized TF-IDF × 0.40)
+
(Normalized PubMed × 0.20)
+
(Coverage × 0.40)
```

Notes:

-   Normalize TF-IDF across retrieved diseases.
-   Normalize PubMed across retrieved diseases.
-   Coverage is already bounded between 0 and 1.

Avoid using raw sums directly.

------------------------------------------------------------------------

# Task 4 -- Return More Information

Each ranked disease should include:

``` python
{
    "disease": "...",
    "matchedSymptoms": [...],
    "matchedCount": ...,
    "totalSymptoms": ...,
    "coverage": ...,
    "totalWeight": ...,
    "pubmedScore": ...,
    "score": ...,
    "confidence": ...
}
```

This makes debugging and future UI development easier.

------------------------------------------------------------------------

# Task 5 -- Test Multiple Clinical Scenarios

Do not validate the ranker using only one symptom set.

Recommended test cases:

### Respiratory

-   Fever
-   Cough
-   Dyspnea

Expected candidates include:

-   COVID-19
-   Influenza
-   Pneumonia
-   Bronchitis

------------------------------------------------------------------------

### Cardiac

-   Chest Pain
-   Dyspnea

Expected candidates should include cardiac and respiratory diseases.

------------------------------------------------------------------------

### Gastrointestinal

-   Abdominal Pain
-   Vomiting

Expected candidates should include gastrointestinal disorders.

------------------------------------------------------------------------

### Neurological

-   Headache
-   Fever
-   Neck Stiffness

Expected candidates should include neurological infections where
appropriate.

The objective is not perfect diagnosis, but clinically reasonable
ranking.

------------------------------------------------------------------------

# What NOT to Implement Yet

Do not implement:

-   Bayesian score updates
-   Symptom specificity
-   Question Engine
-   BioGPT improvements

These belong to later phases.

------------------------------------------------------------------------

# Definition of Done

Phase 4.1 is complete when:

-   Retrieval returns totalSymptoms.
-   Coverage is calculated.
-   Ranking uses normalized signals.
-   Confidence is recalculated.
-   Rankings become more clinically meaningful.
-   Multiple clinical scenarios have been tested successfully.

------------------------------------------------------------------------

# Next Phase

After Phase 4.1 is complete:

**Phase 4.2 -- Symptom Specificity**

This will introduce rarity-based weighting before moving on to the
Question Engine.
