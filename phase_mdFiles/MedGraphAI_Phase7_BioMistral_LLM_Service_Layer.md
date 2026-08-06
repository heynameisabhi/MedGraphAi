# MedGraphAI -- Phase 7: BioMistral LLM Service Layer

## Objective

Integrate **BioMistral** into MedGraphAI.

The Knowledge Graph and Medical Reasoning Engine remain responsible for
diagnosis.

BioMistral is responsible for:

-   Explaining the diagnosis
-   Producing a clinical summary
-   Explaining the reasoning
-   Generating a structured report
-   (Future) Rephrasing follow-up questions

------------------------------------------------------------------------

## Architecture

``` text
Patient
    │
    ▼
Diagnosis Orchestrator
    │
    ▼
Diagnosis State
    │
    ▼
Prompt Builder
    │
    ▼
BioMistral
    │
    ▼
Report Parser
    │
    ▼
Clinical Report
```

------------------------------------------------------------------------

## Project Structure

``` text
app/
├── llm/
│   ├── __init__.py
│   ├── client.py
│   ├── prompt_builder.py
│   ├── biomistral.py
│   ├── parser.py
│   ├── templates.py
│   ├── models.py
│   └── test_llm.py
└── main.py
```

------------------------------------------------------------------------

## Module Responsibilities

### models.py

Defines:

``` python
from dataclasses import dataclass

@dataclass
class ClinicalReport:
    summary: str
    reasoning: str
    recommendations: list
    disclaimer: str
```

### templates.py

Store all prompt templates.

### prompt_builder.py

Convert a DiagnosisState into a BioMistral prompt.

### biomistral.py

Communicate with BioMistral and return raw responses.

### client.py

Single interface used by the Diagnosis Orchestrator.

``` python
report = LLMClient().generate_report(state)
```

### parser.py

Convert raw BioMistral output into a ClinicalReport object.

------------------------------------------------------------------------

## Expected Input

``` python
{
    "patientSymptoms": ["Fever", "Cough", "Dyspnea"],
    "deniedSymptoms": ["Loss of Smell"],
    "topDiseases": [
        {"disease": "COVID-19", "confidence": 92.4},
        {"disease": "Influenza", "confidence": 42.6}
    ]
}
```

------------------------------------------------------------------------

## Prompt

``` text
You are assisting a clinical decision support system.

The diagnosis has already been determined by a deterministic knowledge graph.

Patient Symptoms:
- Fever
- Cough
- Dyspnea

Denied Symptoms:
- Loss of Smell

Differential Diagnosis:
1. COVID-19 (92.4%)
2. Influenza (42.6%)

Tasks:
- Summarize the findings.
- Explain the top diagnosis.
- Briefly explain alternative diagnoses.
- Recommend next steps.
- Include a disclaimer.

Only use the supplied information.
Do not invent medications, tests, treatments or complications.
```

------------------------------------------------------------------------

## Expected Output

``` python
ClinicalReport(
    summary="...",
    reasoning="...",
    recommendations=["..."],
    disclaimer="..."
)
```

------------------------------------------------------------------------

## Workflow

``` text
Diagnosis State
      │
      ▼
Prompt Builder
      │
      ▼
BioMistral
      │
      ▼
Parser
      │
      ▼
Clinical Report
      │
      ▼
FastAPI Response
```

------------------------------------------------------------------------

## Definition of Done

-   Prompt Builder implemented.
-   Prompt templates centralized.
-   BioMistral integrated.
-   Parser returns ClinicalReport.
-   Diagnosis Orchestrator communicates only through client.py.
-   API/frontend receives structured reports only.

------------------------------------------------------------------------

## Scope

For Version 1:

-   Only BioMistral will be integrated.
-   No multi-provider abstraction is required.
-   The design should remain modular for future expansion.

------------------------------------------------------------------------

## Next Phase

Phase 8 -- FastAPI Integration
