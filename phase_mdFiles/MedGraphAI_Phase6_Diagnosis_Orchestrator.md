# MedGraphAI -- Phase 6: Diagnosis Orchestrator

## Objective

The Diagnosis Orchestrator is the central controller of MedGraphAI. It
coordinates all existing modules, maintains the consultation state, and
controls the complete diagnostic workflow. It does **not** duplicate the
logic of NLP, graph retrieval, ranking, or question generation.

------------------------------------------------------------------------

## Architecture

``` text
                        Diagnosis Orchestrator
                                │
        ┌───────────────────────┼────────────────────────┐
        │                       │                        │
        ▼                       ▼                        ▼
   NLP Engine            Graph Retriever         Medical Reasoning
        │                       │                        │
        └───────────────────────┼────────────────────────┘
                                │
                                ▼
                      Dynamic Question Engine
                                │
                                ▼
                         Patient Session
                                │
                                ▼
                         Next Action Decision
```

------------------------------------------------------------------------

## Project Structure

``` text
app/
├── graph/
├── nlp/
├── reasoning/
├── question_engine/
├── diagnosis/
│   ├── orchestrator.py
│   ├── state.py
│   ├── response.py
│   └── test_orchestrator.py
├── llm/
└── main.py
```

------------------------------------------------------------------------

## Responsibilities

### state.py

Stores: - Patient input - Confirmed symptoms - Denied symptoms -
Extracted entities - Normalized symptoms - Candidate diseases - Ranked
diseases - Asked questions - Current question - Diagnosis readiness -
Confidence

### response.py

Standard response model.

Question required:

``` json
{
  "status":"QUESTION_REQUIRED",
  "question":"Do you have shortness of breath?",
  "confidence":68.4,
  "topDiseases":["COVID-19","Influenza","Pneumonia"]
}
```

Diagnosis ready:

``` json
{
  "status":"DIAGNOSIS_READY",
  "diagnosis":"COVID-19",
  "confidence":94.6
}
```

### orchestrator.py

Workflow:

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
Update Session
      │
      ▼
Retrieve Diseases
      │
      ▼
Rank Diseases
      │
      ▼
Confidence Check
      │
 ┌────┴────┐
 │         │
 ▼         ▼
High      Low
 │         │
 ▼         ▼
Return   Generate
Diagnosis Question
```

------------------------------------------------------------------------

## Public Methods

``` python
orchestrator.start("I have fever and cough.")
```

``` python
orchestrator.answer(symptom="Dyspnea", response=True)
```

``` python
state = orchestrator.get_state()
```

------------------------------------------------------------------------

## Expected Input

Initial:

``` text
I have fever and cough.
```

Follow-up:

``` text
Yes
```

or

``` text
No
```

------------------------------------------------------------------------

## Expected Output

Question:

``` json
{
  "status":"QUESTION_REQUIRED",
  "question":"Do you have shortness of breath?",
  "confidence":68.4
}
```

Diagnosis:

``` json
{
  "status":"DIAGNOSIS_READY",
  "diagnosis":"COVID-19",
  "confidence":94.6
}
```

------------------------------------------------------------------------

## Diagnostic Loop

``` text
Patient Input
      │
      ▼
NLP
      │
      ▼
Normalization
      │
      ▼
Graph Retrieval
      │
      ▼
Medical Reasoning
      │
      ▼
Confidence Check
      │
      ├──────────────┐
      │              │
      ▼              ▼
 High             Low
      │              │
      ▼              ▼
Diagnosis     Question Engine
      │              │
      │              ▼
      │        Patient Answer
      │              │
      └──────────────┘
```

------------------------------------------------------------------------

## Definition of Done

-   DiagnosisState implemented.
-   Diagnosis Orchestrator coordinates all modules.
-   Multi-turn consultation supported.
-   Consistent response schema.
-   Frontend communicates only with the orchestrator.
-   No business logic duplicated.

------------------------------------------------------------------------

## Next Phase

**Phase 7 -- BioGPT Integration**
