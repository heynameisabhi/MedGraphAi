# MedGraphAI -- Phase 9: React Frontend (Clinical Chat Interface)

## Objective

Build a modern React-based clinical decision support interface that
communicates with the FastAPI backend and guides users through an
interactive diagnostic session.

The frontend is **not** a generic AI chatbot. It should present
MedGraphAI as a structured clinical assessment platform powered by a
Knowledge Graph and BioMistral.

------------------------------------------------------------------------

# System Architecture

``` text
                    React Frontend
                          │
                          ▼
                   FastAPI Backend
                          │
                          ▼
              Diagnosis Orchestrator
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
 Knowledge Graph   Question Engine    BioMistral
```

------------------------------------------------------------------------

# Recommended Tech Stack

-   Next.js 16
-   React 19
-   TypeScript
-   Tailwind CSS
-   shadcn/ui
-   TanStack Query
-   Axios
-   Framer Motion

------------------------------------------------------------------------

# Recommended Project Structure

``` text
frontend/
│
├── app/
│   ├── page.tsx
│   ├── diagnosis/
│   └── report/
│
├── components/
│   ├── chat/
│   │   ├── ChatWindow.tsx
│   │   ├── MessageBubble.tsx
│   │   ├── InputBox.tsx
│   │   └── TypingIndicator.tsx
│   │
│   ├── diagnosis/
│   │   ├── ConfidenceCard.tsx
│   │   ├── ProgressCard.tsx
│   │   ├── DifferentialCard.tsx
│   │   └── EvidenceCard.tsx
│   │
│   ├── report/
│   │   ├── Summary.tsx
│   │   ├── Recommendations.tsx
│   │   └── Disclaimer.tsx
│
├── lib/
│   ├── api.ts
│   └── session.ts
│
└── types/
```

------------------------------------------------------------------------

# User Flow

## Step 1 -- Landing Page

Prompt:

``` text
Describe the symptoms you're experiencing.

Examples:
"I have fever and cough."
"My chest hurts when I breathe."
"I've had a headache for three days."
```

------------------------------------------------------------------------

## Step 2 -- Start Diagnosis

User input:

``` text
I have fever and cough.
```

API:

``` http
POST /api/v1/diagnosis/start
```

Response:

``` json
{
  "status":"QUESTION_REQUIRED",
  "sessionId":"abc123",
  "question":"Do you have shortness of breath?"
}
```

------------------------------------------------------------------------

## Step 3 -- Interactive Questioning

User answers:

``` text
Yes
```

Frontend calls:

``` http
POST /api/v1/diagnosis/answer
```

Continue until:

``` json
{
  "status":"DIAGNOSIS_READY"
}
```

------------------------------------------------------------------------

## Step 4 -- Report Screen

Display:

-   Likely Diagnosis
-   Confidence
-   Matched Symptoms
-   Differential Diagnosis
-   Clinical Summary
-   Reasoning
-   Recommendations
-   Disclaimer

------------------------------------------------------------------------

# Evidence Card

Display graph-derived evidence separately from the LLM report.

Example:

``` text
Graph Evidence

Matched Symptoms
✔ Fever
✔ Cough
✔ Dyspnea

Coverage
3 / 5 (60%)

Confidence
92.4%
```

------------------------------------------------------------------------

# Progress Indicators

Display progress during questioning.

Examples:

``` text
Symptoms Collected

████████░░

4 of 6
```

or

``` text
Confidence

███████░░░

78%
```

------------------------------------------------------------------------

# API Client

Create a single API wrapper.

``` typescript
class DiagnosisAPI {
    start()
    answer()
    report()
}
```

Components should never call Axios directly.

------------------------------------------------------------------------

# State Management

Use React Context for Version 1.

Store:

-   sessionId
-   messages
-   currentQuestion
-   confidence
-   report
-   evidence

Redux is not required.

------------------------------------------------------------------------

# UI & Theme

Recommended style:

-   White background
-   Soft blue accents
-   Green for confirmed symptoms
-   Orange for active questions
-   Red only for warnings/errors

Use subtle animations:

-   Message fade-in
-   Typing indicator
-   Progress animation
-   Confidence animation

------------------------------------------------------------------------

# Component Layout

``` text
Home Page
│
├── Chat Window
├── Input Box
├── Progress Card
└── Confidence Card

↓

Diagnosis Complete

├── Diagnosis Card
├── Evidence Card
├── Differential Diagnosis Card
├── Clinical Summary
├── Recommendations
└── Disclaimer
```

------------------------------------------------------------------------

# Implementation Guidelines

-   Keep UI components reusable.
-   Separate presentation from API logic.
-   Consume only FastAPI endpoints.
-   Never perform diagnosis on the frontend.
-   Render graph evidence separately from LLM-generated explanations.

------------------------------------------------------------------------

# Definition of Done

-   Complete diagnostic conversation supported.
-   Real-time follow-up questions displayed.
-   Confidence and progress visible.
-   Evidence displayed independently.
-   Final clinical report rendered cleanly.
-   Frontend communicates only with FastAPI.

------------------------------------------------------------------------

# Version 1 Completion

After Phase 9, MedGraphAI Version 1 is feature complete.

------------------------------------------------------------------------

# Version 2 Roadmap

Expand the Knowledge Graph with:

-   Drug nodes
-   Test nodes
-   Risk factor nodes
-   Complication nodes
-   Disease-to-disease relationships
-   Symptom specificity scores
-   Emergency flags
-   Clinical guideline links
-   PubMed evidence

The existing architecture will support these additions with minimal
structural changes.
