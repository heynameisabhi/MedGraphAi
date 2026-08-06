# MedGraphAI -- Phase 7 Review & Recommended Improvements

## Status

**Phase 7 (BioMistral LLM Service Layer) is successfully implemented.**

This document summarizes the recommended improvements before considering
the system production-ready.

------------------------------------------------------------------------

## 1. Prevent Hallucinated Medical Information

### Issue

The LLM currently generates recommendations such as diagnostic tests or
treatments even though the current Knowledge Graph contains only
**Disease** and **Symptom** nodes.

### Recommendation

Update the prompt with instructions like:

``` text
Only use the information provided in this prompt.

Do not invent:
- laboratory tests
- medications
- treatments
- complications
- risk factors

If information is unavailable, explicitly state that it is not available in the current knowledge graph.
```

### Benefit

-   Prevents hallucinations.
-   Keeps the Knowledge Graph as the source of truth.
-   Produces evidence-grounded reports.

------------------------------------------------------------------------

## 2. Standardize Confidence Representation

### Current

``` json
{
  "confidence": 92.4
}
```

### Recommended

Option A

``` json
{
  "confidence": "92.4%"
}
```

Option B (Preferred)

``` json
{
  "confidence": 0.924
}
```

Use one format consistently throughout the project.

------------------------------------------------------------------------

## 3. Explain Alternative Diagnoses

### Current

``` json
[
  {
    "disease": "Influenza",
    "confidence": 42.6
  }
]
```

### Recommended

``` json
[
  {
    "disease": "Influenza",
    "confidence": 42.6,
    "reason": "Lower symptom coverage than COVID-19."
  }
]
```

Possible reasons:

-   Lower symptom coverage
-   Lower weighted retrieval score
-   Fewer matched symptoms
-   Confidence reduced after follow-up questioning

------------------------------------------------------------------------

## 4. Reference Graph Evidence

### Current

    The patient's symptoms strongly align with COVID-19.

### Recommended

    The graph-based reasoning engine matched 3 of 5 known symptoms for COVID-19.

    The weighted retrieval score ranked COVID-19 highest among all candidate diseases.

    Follow-up questioning increased diagnostic confidence.

This makes the explanation traceable to graph evidence.

------------------------------------------------------------------------

## 5. Extend ClinicalReport Metadata

### Current

``` python
ClinicalReport(
    summary,
    reasoning,
    recommendations,
    disclaimer
)
```

### Recommended

``` python
ClinicalReport(
    summary,
    reasoning,
    recommendations,
    disclaimer,
    generated_at,
    model_name,
    model_version,
    processing_time
)
```

Useful metadata:

-   generated_at
-   model_name
-   model_version
-   processing_time
-   prompt_version (optional)

------------------------------------------------------------------------

## Prompt Improvements

Recommended additions:

``` text
The diagnosis has already been determined by the deterministic reasoning engine.

Do NOT modify the diagnosis.

Only explain the diagnosis using the supplied evidence.

Do not invent tests, medications, treatments, complications, or risk factors.

If information is missing from the graph, explicitly mention that it is unavailable.
```

------------------------------------------------------------------------

## Priority

### High Priority

-   Prevent hallucinated content.
-   Reference graph evidence.
-   Standardize confidence values.

### Medium Priority

-   Explain lower-ranked diagnoses.
-   Extend ClinicalReport metadata.

------------------------------------------------------------------------

## Expected Outcome

After these improvements:

-   Explanations become evidence-driven.
-   Reports remain aligned with the Knowledge Graph.
-   Differential diagnoses become more transparent.
-   Outputs become easier to audit and debug.
-   MedGraphAI follows GraphRAG principles more closely.

The Knowledge Graph remains the reasoning engine, while BioMistral
focuses on generating natural-language explanations from deterministic
graph evidence.
