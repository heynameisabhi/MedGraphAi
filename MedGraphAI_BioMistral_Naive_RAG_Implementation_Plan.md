# MedGraphAI --- BioMistral Direct vs Naive RAG Implementation Plan

## 1. Objective

Add a **Naive RAG pipeline** to the existing MedGraphAI project and
compare its output with a **direct BioMistral pipeline**.

The experiment will use a manageable set of MIMIC-IV patient-history
data downloaded from Kaggle.

### Required comparison

The same user query must be processed through:

``` text
Pipeline A:
User Query → BioMistral → Response A

Pipeline B:
User Query → Embedding → Vector Search over MIMIC-IV histories
           → Retrieved Patient Context → BioMistral → Response B
```

The purpose is to observe how BioMistral's response changes when
relevant patient-history context is supplied through Naive RAG.

------------------------------------------------------------------------

## 2. Scope

### In scope

-   Download the provided MIMIC-IV Kaggle dataset.
-   Inspect and understand its file structure.
-   Identify the patient-history records available in the dataset.
-   Convert the relevant MIMIC-IV records into readable patient-history
    documents.
-   Chunk the patient histories.
-   Generate embeddings.
-   Store embeddings in a local vector index.
-   Store the corresponding text and metadata.
-   Implement direct BioMistral inference.
-   Implement Naive RAG retrieval.
-   Pass retrieved context to BioMistral.
-   Expose both pipelines through the existing MedGraphAI backend.
-   Compare the two responses.
-   Keep the implementation modular so it can later be compared with the
    existing Graph RAG pipeline.

### Out of scope for the first implementation

-   Replacing Neo4j.
-   Implementing Graph RAG changes.
-   Building a production-grade vector database.
-   Fine-tuning BioMistral.
-   Building an automated medical diagnosis system.
-   Adding complex reranking or hybrid retrieval.
-   Optimizing the system for production-scale MIMIC-IV.

------------------------------------------------------------------------

# 3. Target Architecture

``` text
                         MedGraphAI
                              |
                         User Query
                              |
                  +-----------+-----------+
                  |                       |
                  v                       v
        Direct BioMistral          Naive RAG Pipeline
                  |                       |
                  |                Query Embedding
                  |                       |
                  |                Vector Search
                  |                       |
                  |                MIMIC-IV Context
                  |                       |
                  |                Context + Query
                  |                       |
                  +-----------+-----------+
                              |
                              v
                         BioMistral
                              |
                    +---------+---------+
                    |                   |
              Response A          Response B
                    |                   |
                    +---------+---------+
                              |
                              v
                         Comparison
```

The existing Neo4j/Graph RAG pipeline remains separate.

Later, MedGraphAI can support:

``` text
Direct BioMistral
        |
Naive RAG + BioMistral
        |
Graph RAG + BioMistral
        |
Hybrid RAG + BioMistral
```

------------------------------------------------------------------------

# 4. Proposed Technology Stack

  Component                 Technology
  ------------------------- -------------------------------------
  Backend                   Existing MedGraphAI FastAPI backend
  LLM                       BioMistral
  Dataset                   MIMIC-IV Kaggle dataset
  Embedding model           Sentence Transformers
  Initial embedding model   `all-MiniLM-L6-v2`
  Vector index              FAISS
  Metadata storage          JSON / Pickle
  Graph database            Existing Neo4j implementation
  Frontend                  Existing MedGraphAI React frontend
  Language                  Python

FAISS is recommended initially because the goal is a controlled
experiment rather than production infrastructure.

------------------------------------------------------------------------

# 5. Phase 1 --- Inspect the Existing MedGraphAI Project

## Goal

Understand where the new pipeline should be integrated without
disrupting the existing Graph RAG implementation.

### Tasks

-   Identify the FastAPI entry point.
-   Identify existing API routes.
-   Identify the existing BioMistral/model service.
-   Identify existing query-processing logic.
-   Identify the existing Neo4j service.
-   Identify existing configuration/environment files.
-   Identify existing frontend API integration.
-   Decide where the Naive RAG service should live.

### Expected result

A clear integration point such as:

``` text
backend/
├── api/
├── services/
│   ├── biomistral_service.py
│   ├── graph_rag_service.py
│   └── naive_rag_service.py
└── ...
```

Do not modify Graph RAG logic unnecessarily.

------------------------------------------------------------------------

# 6. Phase 2 --- Download and Inspect MIMIC-IV

## Goal

Obtain the MIMIC-IV sample provided through Kaggle and understand its
actual structure before processing it.

### Current download approach

``` python
import kagglehub

path = kagglehub.dataset_download(
    "mehrnooshazizi/mimic-iv-dataset"
)

print("Path to dataset files:", path)
```

### Important

Do not assume that the downloaded dataset is already formatted as 100
patient-history text files.

First inspect:

-   Folder names.
-   CSV files.
-   Patient identifiers.
-   Admission records.
-   Diagnosis records.
-   Procedures.
-   Medications.
-   Laboratory information.
-   Any already-prepared patient history files.

### Tasks

1.  Download dataset.
2.  Print the directory structure.
3.  Inspect column names.
4.  Determine which tables contain patient-level information.
5.  Determine how patient records can be linked.
6.  Determine how many patients are actually available.
7.  Select the subset required for the experiment.

### Expected result

A documented mapping such as:

``` text
patients.csv
    ↓
patient identifiers

admissions.csv
    ↓
hospital admissions

diagnoses.csv
    ↓
diagnoses

procedures.csv
    ↓
procedures

prescriptions.csv
    ↓
medications
```

The exact mapping must be based on the downloaded dataset rather than
assumed.

------------------------------------------------------------------------

# 7. Phase 3 --- Create Patient History Documents

## Goal

Convert structured MIMIC-IV records into readable patient-history
documents.

For example:

``` text
data/mimic/patient_histories/
├── patient_001.txt
├── patient_002.txt
├── patient_003.txt
└── ...
```

A patient document can follow a structure such as:

``` text
Patient ID: P001

Admission History:
...

Diagnoses:
...

Procedures:
...

Medications:
...

Laboratory Findings:
...

Other Clinical Information:
...
```

## Tasks

-   Group records by patient identifier.
-   Combine relevant clinical information.
-   Normalize missing values.
-   Remove unnecessary technical fields.
-   Preserve important clinical information.
-   Generate one logical history per patient or per clinically
    meaningful record.
-   Save the processed histories.

## Expected result

A collection of readable patient-history documents that can be passed to
the chunking pipeline.

------------------------------------------------------------------------

# 8. Phase 4 --- Chunk Patient Histories

## Goal

Split large patient histories into smaller searchable units.

Initial configuration:

``` text
Chunk size: approximately 500–800 tokens
Overlap: approximately 50–100 tokens
```

The exact values can be adjusted after testing.

## Example

``` text
patient_001.txt
        |
        +--- Chunk 001
        +--- Chunk 002
        +--- Chunk 003
        +--- Chunk 004
```

Each chunk should retain metadata:

``` json
{
  "patient_id": "P001",
  "chunk_id": 3,
  "source": "patient_001.txt",
  "text": "..."
}
```

## Important

The patient ID must remain attached to every chunk so that retrieved
information can be traced back to the correct patient.

------------------------------------------------------------------------

# 9. Phase 5 --- Generate Embeddings

## Goal

Convert every patient-history chunk into a numerical vector.

Install:

``` bash
pip install sentence-transformers
```

Initial model:

``` python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
```

For every chunk:

``` text
Patient History Chunk
        ↓
Embedding Model
        ↓
Vector
```

Example conceptual output:

``` text
Chunk:
"Patient has diabetes and hypertension..."

Embedding:
[0.12, -0.32, 0.44, ...]
```

## Tasks

-   Load chunks.
-   Generate embeddings.
-   Verify embedding dimensions.
-   Save the embeddings.
-   Save metadata in the same order as the embeddings.

------------------------------------------------------------------------

# 10. Phase 6 --- Build the Vector Store

## Goal

Create a local vector index that can be searched using a query
embedding.

Install:

``` bash
pip install faiss-cpu
```

Basic structure:

``` text
vector_store/
├── patient_history.index
└── metadata.pkl
```

### `patient_history.index`

Contains the numerical vectors.

### `metadata.pkl`

Contains information mapping each vector back to:

-   patient ID
-   chunk ID
-   source file
-   original text

Example:

``` python
{
    "patient_id": "P001",
    "chunk_id": 3,
    "source": "patient_001.txt",
    "text": "..."
}
```

## Expected result

A reusable vector store that can be loaded by the MedGraphAI backend
without regenerating embeddings every time.

------------------------------------------------------------------------

# 11. Phase 7 --- Implement Direct BioMistral Pipeline

## Goal

Create the baseline implementation requested by the guide.

Pipeline:

``` text
Query
  ↓
BioMistral
  ↓
Response
```

No retrieval should happen.

No MIMIC context should be injected.

## Suggested service

``` text
services/biomistral_service.py
```

Conceptual interface:

``` python
response = biomistral_service.generate(query)
```

This should return:

``` json
{
  "response": "...",
  "pipeline": "direct_biomistral"
}
```

------------------------------------------------------------------------

# 12. Phase 8 --- Implement Naive RAG Retrieval

## Goal

Retrieve the most relevant MIMIC-IV patient-history chunks for a user
query.

Pipeline:

``` text
User Query
    ↓
Embedding Model
    ↓
Query Vector
    ↓
FAISS Similarity Search
    ↓
Top-K Chunks
```

Initial retrieval setting:

``` text
top_k = 3 or 5
```

Start with `top_k = 5` and evaluate whether fewer chunks produce better
responses.

## Example

User query:

``` text
What conditions could explain frequent urination and increased thirst?
```

The query is embedded and searched against the patient-history vectors.

Returned context:

``` text
Patient P023
Chunk 4
...

Patient P071
Chunk 2
...

Patient P011
Chunk 7
...
```

------------------------------------------------------------------------

# 13. Phase 9 --- Implement Naive RAG + BioMistral

## Goal

Pass retrieved patient context to BioMistral.

Pipeline:

``` text
User Query
    ↓
Query Embedding
    ↓
FAISS Retrieval
    ↓
Relevant Patient History
    ↓
Prompt Construction
    ↓
BioMistral
    ↓
Response
```

The prompt should clearly separate:

1.  System instructions.
2.  Retrieved patient context.
3.  User query.

Conceptual prompt:

``` text
You are a medical information assistant.

Use the provided patient history as context when answering
the user's question.

Patient History:
----------------
{retrieved_context}
----------------

Question:
{query}

Answer using the available context. Do not invent patient
information that is not present in the provided context.
```

The actual prompt should be adjusted after testing BioMistral's
behavior.

------------------------------------------------------------------------

# 14. Phase 10 --- Create a Unified API

Instead of creating completely separate applications, expose both
pipelines from the existing MedGraphAI backend.

Possible endpoint:

``` text
POST /api/rag/compare
```

Request:

``` json
{
  "query": "What could explain the patient's symptoms?"
}
```

Response:

``` json
{
  "query": "What could explain the patient's symptoms?",
  "direct_response": "...",
  "rag_response": "...",
  "retrieved_context": [
    {
      "patient_id": "P023",
      "chunk_id": 4,
      "score": 0.87
    }
  ]
}
```

This allows the frontend to display both answers side by side.

------------------------------------------------------------------------

# 15. Phase 11 --- Frontend Comparison Interface

A simple MedGraphAI screen can contain:

``` text
--------------------------------------------------
                    MedGraphAI
--------------------------------------------------

Query:
[ What could explain these symptoms?          ]

                    [Compare]

--------------------------------------------------

DIRECT BIOMISTRAL

Response:
...

--------------------------------------------------

NAIVE RAG + BIOMISTRAL

Retrieved Patient Context:
...

Response:
...

--------------------------------------------------
```

The first implementation does not need a complicated UI.

The main goal is to make the response difference easy for the guide to
inspect.

------------------------------------------------------------------------

# 16. Phase 12 --- Add Response Comparison

Initially, manual comparison is enough.

Compare:

### Direct BioMistral

-   Does it provide a generic response?
-   Does it mention a specific patient?
-   Does it lack patient-specific information?
-   Does it hallucinate patient details?

### Naive RAG + BioMistral

-   Does it use retrieved patient history?
-   Does it provide patient-specific context?
-   Does it identify information present in the retrieved records?
-   Does the answer change meaningfully?
-   Does retrieval introduce irrelevant information?

Record observations for several queries.

------------------------------------------------------------------------

# 17. Phase 13 --- Test With Controlled Queries

Use the **same queries** for both pipelines.

Example categories:

### Symptom-based queries

``` text
What conditions are associated with these symptoms?
```

### Diagnosis-based queries

``` text
What diagnosis is documented for this patient?
```

### Medication-based queries

``` text
What medications are associated with this patient's history?
```

### History-based queries

``` text
What are the major clinical events in this patient's history?
```

The same query must be sent to both pipelines when comparing them.

------------------------------------------------------------------------

# 18. Phase 14 --- Evaluate Retrieval

Before focusing only on the final answer, verify that Naive RAG is
retrieving useful information.

For every query, record:

``` text
Query
↓
Top-K retrieved chunks
↓
Patient IDs
↓
Similarity scores
↓
Relevance
```

Example:

``` text
Query: What diagnoses are present?

Top 5:
1. P023 — score 0.91 — Relevant
2. P023 — score 0.87 — Relevant
3. P071 — score 0.80 — Partially relevant
4. P011 — score 0.76 — Irrelevant
5. P044 — score 0.73 — Irrelevant
```

This helps identify whether poor answers are caused by:

-   Bad retrieval.
-   Poor prompt construction.
-   BioMistral generation.
-   Insufficient patient context.

------------------------------------------------------------------------

# 19. Phase 15 --- Keep the Experiment Reproducible

Create configuration values rather than hard-coding them everywhere.

Example:

``` text
EMBEDDING_MODEL=all-MiniLM-L6-v2
TOP_K=5
VECTOR_INDEX_PATH=vector_store/patient_history.index
METADATA_PATH=vector_store/metadata.pkl
```

Keep:

``` text
data/
vector_store/
scripts/
services/
```

separate.

Do not regenerate embeddings whenever the API starts.

The intended workflow is:

``` text
Prepare data
    ↓
Generate embeddings
    ↓
Build vector index
    ↓
Start MedGraphAI
    ↓
Load existing vector index
    ↓
Run queries
```

------------------------------------------------------------------------

# 20. Suggested Project Structure

Adapt this to the existing MedGraphAI structure rather than replacing
it:

``` text
MedGraphAI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── diagnosis.py
│   │   │       ├── rag.py
│   │   │       └── graph_rag.py
│   │   │
│   │   ├── services/
│   │   │   ├── biomistral_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── naive_rag_service.py
│   │   │   └── graph_rag_service.py
│   │   │
│   │   ├── vector_store/
│   │   │   ├── patient_history.index
│   │   │   └── metadata.pkl
│   │   │
│   │   └── main.py
│   │
│   ├── data/
│   │   └── mimic/
│   │       ├── raw/
│   │       └── patient_histories/
│   │
│   └── scripts/
│       ├── download_mimic.py
│       ├── prepare_patient_histories.py
│       └── create_embeddings.py
│
├── frontend/
│
└── README.md
```

The exact directory names should follow your current MedGraphAI
repository conventions.

------------------------------------------------------------------------

# 21. Implementation Order

Do the implementation in this exact order.

## Milestone 1 --- Dataset

-   [ ] Download MIMIC-IV from Kaggle.
-   [ ] Inspect the downloaded directory.
-   [ ] Identify the relevant patient-level files.
-   [ ] Identify the available patient records.
-   [ ] Document the relevant columns.

## Milestone 2 --- Patient Histories

-   [ ] Select the required patient subset.
-   [ ] Combine relevant records.
-   [ ] Create readable patient-history documents.
-   [ ] Validate several generated patient histories manually.

## Milestone 3 --- Embeddings

-   [ ] Install Sentence Transformers.
-   [ ] Implement chunking.
-   [ ] Generate embeddings.
-   [ ] Save embeddings.
-   [ ] Save metadata.

## Milestone 4 --- Vector Store

-   [ ] Install FAISS.
-   [ ] Build FAISS index.
-   [ ] Save index to disk.
-   [ ] Implement index loading.
-   [ ] Test similarity search manually.

## Milestone 5 --- Direct BioMistral

-   [ ] Connect existing BioMistral implementation.
-   [ ] Create direct query function.
-   [ ] Test multiple queries.
-   [ ] Save sample responses.

## Milestone 6 --- Naive RAG

-   [ ] Embed user query.
-   [ ] Search FAISS.
-   [ ] Retrieve top-K chunks.
-   [ ] Build context.
-   [ ] Create RAG prompt.
-   [ ] Send context + query to BioMistral.
-   [ ] Return response and retrieval metadata.

## Milestone 7 --- API

-   [ ] Add Naive RAG endpoint.
-   [ ] Add direct BioMistral endpoint if required.
-   [ ] Add comparison endpoint.
-   [ ] Test using Postman.

## Milestone 8 --- Frontend

-   [ ] Add query input.
-   [ ] Add comparison action.
-   [ ] Display direct BioMistral response.
-   [ ] Display retrieved context.
-   [ ] Display Naive RAG response.

## Milestone 9 --- Evaluation

-   [ ] Prepare a fixed test-query set.
-   [ ] Run every query through both pipelines.
-   [ ] Record retrieved chunks.
-   [ ] Compare responses.
-   [ ] Record observations.
-   [ ] Identify cases where RAG helps.
-   [ ] Identify cases where RAG hurts.

------------------------------------------------------------------------

# 22. Important Design Decisions

## Do not use Neo4j for this Naive RAG experiment

Neo4j should remain associated with the Graph RAG part of MedGraphAI.

Naive RAG should use:

``` text
MIMIC-IV
   ↓
Embeddings
   ↓
FAISS
```

This makes the comparison technically meaningful.

------------------------------------------------------------------------

## Use the same BioMistral model

Both pipelines must use the same BioMistral configuration wherever
possible.

Otherwise the comparison becomes less controlled.

``` text
Pipeline A:
Same BioMistral

Pipeline B:
Same BioMistral
```

The main variable should be:

``` text
No retrieved context
        VS
Retrieved MIMIC-IV context
```

------------------------------------------------------------------------

# 23. Experimental Variables

Keep these constant initially:

  Variable              Direct          Naive RAG
  --------------------- --------------- ------------
  BioMistral model      Same            Same
  Generation settings   Same            Same
  User query            Same            Same
  Embedding model       N/A             Same
  Retrieved context     None            Top-K
  Patient data          None            MIMIC-IV
  Prompt                Direct prompt   RAG prompt

The primary independent variable is the **presence of retrieved patient
context**.

------------------------------------------------------------------------

# 24. Expected Output

For a given query:

``` text
QUERY
↓
"What diagnoses are documented for this patient?"
```

You should be able to produce:

``` text
DIRECT BIOMISTRAL
-----------------
Response:
...

NAIVE RAG
---------
Retrieved:
Patient P023
Chunk 2
Similarity: 0.89

Patient P023
Chunk 5
Similarity: 0.84

Response:
...

OBSERVATION
-----------
Direct BioMistral produced a general response.

Naive RAG incorporated information retrieved from the
patient history.
```

The observation should be based on the actual output, not predetermined.

------------------------------------------------------------------------

# 25. Later Extension --- Graph RAG Comparison

Once the requested experiment works, the architecture can be extended:

``` text
                    Same Query
                        |
        +---------------+---------------+
        |               |               |
        v               v               v
     Direct         Naive RAG       Graph RAG
   BioMistral       + BioMistral    + BioMistral
        |               |               |
        v               v               v
     Answer A        Answer B        Answer C
        |               |               |
        +---------------+---------------+
                        |
                        v
                   Evaluation
```

Eventually:

``` text
Direct BioMistral
        VS
Naive RAG
        VS
Graph RAG
        VS
Hybrid RAG
```

This can become a strong experimental component of the MedGraphAI
project.

------------------------------------------------------------------------

# 26. Final Deliverables

The implementation should produce:

### Code

-   MIMIC-IV preprocessing script.
-   Patient-history generation script.
-   Chunking implementation.
-   Embedding generation script.
-   FAISS vector-store creation.
-   Vector retrieval service.
-   Direct BioMistral service.
-   Naive RAG service.
-   API endpoints.
-   Frontend comparison interface.

### Data artifacts

``` text
patient_histories/
vector_store/
    patient_history.index
    metadata.pkl
```

### Demonstration

For the same query:

``` text
Direct BioMistral Response
              VS
Naive RAG + BioMistral Response
```

### Evaluation

A small set of test queries with:

-   Retrieved patients/chunks.
-   Similarity scores.
-   Direct response.
-   RAG response.
-   Qualitative comparison.

------------------------------------------------------------------------

# 27. Recommended Immediate Next Step

Do **not** start by writing the entire RAG pipeline.

First run:

``` python
import kagglehub

path = kagglehub.dataset_download(
    "mehrnooshazizi/mimic-iv-dataset"
)

print("Path to dataset files:", path)
```

Then inspect the downloaded files.

The next implementation step should be:

``` text
MIMIC-IV dataset
      ↓
Inspect structure
      ↓
Identify patient records
      ↓
Create patient_history documents
```

Only after the patient-history format is confirmed should the embedding
pipeline be implemented.

This prevents building an embedding pipeline around assumptions about
the Kaggle dataset's structure.
