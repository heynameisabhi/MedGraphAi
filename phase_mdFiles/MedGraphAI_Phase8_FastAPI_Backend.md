# MedGraphAI -- Phase 8: FastAPI Backend

## Objective

Transform MedGraphAI into a production-ready REST API.

The FastAPI layer **must not contain business logic**. Its
responsibility is to:

-   Receive HTTP requests
-   Validate request payloads
-   Invoke the Diagnosis Orchestrator
-   Return structured JSON responses
-   Manage diagnostic sessions

------------------------------------------------------------------------

# Architecture

``` text
                    React Frontend
                           │
                           ▼
                  FastAPI REST API
                           │
            ┌──────────────┴──────────────┐
            ▼                             ▼
     API Routers                   Session Store
            │                             │
            └──────────────┬──────────────┘
                           ▼
                Diagnosis Orchestrator
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
     NLP Engine      Graph Retrieval    Question Engine
                           │
                           ▼
                  Medical Reasoning
                           │
                           ▼
                    BioMistral Service
                           │
                           ▼
                    Structured Response
```

------------------------------------------------------------------------

# Recommended Project Structure

``` text
app/
│
├── api/
│   ├── main.py
│   ├── config.py
│   ├── dependencies.py
│   ├── schemas.py
│   ├── session_store.py
│   │
│   └── routes/
│       ├── health.py
│       ├── diagnosis.py
│       └── session.py
│
├── diagnosis/
├── graph/
├── llm/
├── nlp/
├── question_engine/
├── reasoning/
└── core/
```

------------------------------------------------------------------------

# API Versioning

Use versioned endpoints from the beginning.

``` text
/api/v1/health
/api/v1/diagnosis/start
/api/v1/diagnosis/answer
/api/v1/diagnosis/report/{sessionId}
/api/v1/session/{sessionId}
```

This allows future API evolution without breaking clients.

------------------------------------------------------------------------

# API Endpoints

## 1. Health Check

### Request

``` http
GET /api/v1/health
```

### Response

``` json
{
  "status": "healthy"
}
```

------------------------------------------------------------------------

## 2. Start Diagnosis

### Request

``` http
POST /api/v1/diagnosis/start
```

``` json
{
  "message": "I have fever and cough."
}
```

### Flow

``` text
Request
   │
   ▼
Validate
   │
   ▼
DiagnosisOrchestrator.start()
   │
   ▼
Question OR Diagnosis
```

### Response (Question Required)

``` json
{
  "status": "QUESTION_REQUIRED",
  "sessionId": "abc123",
  "question": "Do you have shortness of breath?"
}
```

------------------------------------------------------------------------

## 3. Continue Diagnosis

### Request

``` http
POST /api/v1/diagnosis/answer
```

``` json
{
  "sessionId": "abc123",
  "answer": true
}
```

### Response

``` json
{
  "status": "QUESTION_REQUIRED",
  "question": "Have you experienced loss of smell?"
}
```

------------------------------------------------------------------------

## 4. Final Report

### Request

``` http
GET /api/v1/diagnosis/report/{sessionId}
```

### Response

``` json
{
  "status": "COMPLETE",
  "report": {},
  "evidence": {}
}
```

------------------------------------------------------------------------

## 5. Session Status

### Request

``` http
GET /api/v1/session/{sessionId}
```

### Response

``` json
{
  "currentQuestion": "Do you have shortness of breath?",
  "confirmedSymptoms": [
    "Fever",
    "Cough"
  ],
  "deniedSymptoms": [],
  "confidence": 0.82
}
```

------------------------------------------------------------------------

# Request Models (schemas.py)

``` python
from pydantic import BaseModel

class DiagnosisRequest(BaseModel):
    message: str


class AnswerRequest(BaseModel):
    sessionId: str
    answer: bool
```

------------------------------------------------------------------------

# Response Models

``` python
from pydantic import BaseModel

class DiagnosisResponse(BaseModel):
    status: str
    sessionId: str | None = None
    question: str | None = None
    report: dict | None = None
    evidence: dict | None = None
```

------------------------------------------------------------------------

# Session Store

For Version 1, maintain an in-memory dictionary.

``` text
sessionId
      │
      ▼
DiagnosisState
```

Later this can be replaced by Redis or a database.

------------------------------------------------------------------------

# Error Handling

Handle:

-   Invalid session ID
-   Empty message
-   No symptoms extracted
-   Invalid answer payload
-   Internal server errors

Use appropriate HTTP status codes and descriptive messages.

------------------------------------------------------------------------

# Testing

Use FastAPI TestClient.

Test cases:

-   Health endpoint
-   Start diagnosis
-   Continue diagnosis
-   Retrieve report
-   Invalid session
-   Invalid payload
-   Empty message

------------------------------------------------------------------------

# End-to-End Workflow

``` text
Patient
   │
   ▼
POST /diagnosis/start
   │
   ▼
Diagnosis Orchestrator
   │
   ▼
QUESTION_REQUIRED
   │
   ▼
POST /diagnosis/answer
   │
   ▼
QUESTION_REQUIRED
   │
   ▼
POST /diagnosis/answer
   │
   ▼
DIAGNOSIS_READY
   │
   ▼
BioMistral
   │
   ▼
ClinicalReport
   │
   ▼
GET /diagnosis/report/{sessionId}
   │
   ▼
Frontend
```

------------------------------------------------------------------------

# Implementation Guidelines

-   Keep routers thin.
-   Keep business logic inside Diagnosis Orchestrator.
-   Never access Neo4j directly from API routes.
-   Never call BioMistral directly from API routes.
-   Validate every request with Pydantic.
-   Return structured responses only.
-   Log errors centrally.

------------------------------------------------------------------------

# Definition of Done

-   FastAPI application starts successfully.
-   Interactive Swagger UI available at `/docs`.
-   API versioning implemented.
-   All endpoints operational.
-   Request/response validation implemented.
-   Session management functional.
-   Diagnosis Orchestrator is the only business-logic entry point.
-   Endpoint tests pass.

------------------------------------------------------------------------

# Next Phase

**Phase 9 -- React Frontend**

Build a conversational UI that interacts with the FastAPI backend,
displays follow-up questions, evidence, confidence, and the final
BioMistral-generated clinical report.
