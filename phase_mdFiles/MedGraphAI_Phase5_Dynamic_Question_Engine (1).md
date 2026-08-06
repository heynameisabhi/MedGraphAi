# MedGraphAI -- Phase 5: Dynamic Question Engine

## Objective

Transform MedGraphAI into an iterative clinical reasoning system.

Instead of immediately producing a diagnosis after ranking diseases, the
system should determine the **single most informative question** to ask
the patient next.

------------------------------------------------------------------------

## Overall Architecture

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
Dynamic Question Engine
      │
      ▼
Patient Response
      │
      ▼
Update Symptoms
      │
      ▼
Retrieve + Reason Again
      │
      ▼
Confidence High?
      ├───────────────┐
      │               │
     Yes              No
      │               │
      ▼               │
Retrieve Context       │
      │               │
      ▼               │
BioGPT                │
      │               │
      ▼               │
Diagnosis ◄───────────┘
```

------------------------------------------------------------------------

## Project Structure

``` text
app/
│
├── graph/
│   ├── connection.py
│   ├── retriever.py
│   └── queries.py
│
├── nlp/
│   ├── extractor.py
│   ├── normalizer.py
│   └── synonyms.py
│
├── reasoning/
│   ├── ranker.py
│   ├── confidence.py
│   └── differential.py
│
├── question_engine/
│   ├── engine.py
│   ├── selector.py
│   ├── session.py
│   ├── models.py
│   └── test_engine.py
│
├── llm/
└── main.py
```

------------------------------------------------------------------------

## Module Responsibilities

### session.py

-   Store confirmed symptoms
-   Store denied symptoms
-   Track previously asked questions

### models.py

Contains the Question model:

``` python
Question(
    symptom="Dyspnea",
    score=4,
    diseases_supported=["COVID-19","Pneumonia"],
    diseases_rejected=["Influenza"],
    question="Are you experiencing shortness of breath?"
)
```

### selector.py

-   Build symptom matrix
-   Compute information score
-   Ignore previously asked symptoms
-   Select the best question

### engine.py

-   Receive top ranked diseases
-   Retrieve disease context
-   Build symptom matrix
-   Select best question
-   Return Question object

------------------------------------------------------------------------

## Expected Input

### Ranked Diseases

``` python
[
    {"disease":"COVID-19","confidence":78.2},
    {"disease":"Influenza","confidence":74.8},
    {"disease":"Pneumonia","confidence":71.5}
]
```

### Patient Session

``` python
Confirmed = ["Fever","Cough"]
Denied = []
Asked = ["Fever","Cough"]
```

### Disease Context

Retrieved using:

``` python
retriever.get_disease_context(disease)
```

------------------------------------------------------------------------

## Symptom Matrix Example

  Symptom          COVID   Influenza   Pneumonia
  --------------- ------- ----------- -----------
  Fever              ✓         ✓           ✓
  Cough              ✓         ✓           ✓
  Dyspnea            ✓         ✗           ✓
  Loss of Smell      ✓         ✗           ✗
  Chest Pain         ✗         ✗           ✓
  Chills             ✗         ✓           ✗

Previously confirmed or denied symptoms are excluded.

------------------------------------------------------------------------

## Information Score

``` text
Information Score =
(Number of diseases containing symptom)
×
(Number of diseases NOT containing symptom)
```

Examples:

-   Fever → 3 × 0 = 0
-   Dyspnea → 2 × 1 = 2
-   Loss of Smell → 1 × 2 = 2

------------------------------------------------------------------------

## Expected Output

``` python
Question(
    symptom="Loss of Smell",
    score=2,
    diseases_supported=["COVID-19"],
    diseases_rejected=["Influenza","Pneumonia"],
    question="Have you experienced loss of smell?"
)
```

------------------------------------------------------------------------

## End-to-End Flow

``` text
Patient:
"I have fever and cough."

        │
        ▼
Rank Diseases
        │
        ▼
Question Engine
        │
        ▼
System:
"Do you have shortness of breath?"
        │
        ▼
Patient:
"Yes"
        │
        ▼
Update Session
        │
        ▼
Retrieve + Rank Again
        │
        ▼
Next Best Question
```

------------------------------------------------------------------------

## Out of Scope (Version 1)

-   Bayesian reasoning
-   Entropy calculations
-   Reinforcement learning
-   LLM-generated questions
-   Probability trees

------------------------------------------------------------------------

## Definition of Done

-   Session management implemented
-   Disease contexts retrieved
-   Symptom matrix generated
-   Duplicate questions prevented
-   Best question selected deterministically
-   Question object returned
-   Iterative diagnostic loop enabled

------------------------------------------------------------------------

## Next Phase

**Phase 6 -- Graph Context Builder**

Retrieve structured knowledge for the highest-ranked disease(s) before
BioGPT inference.
