# MedGraphAI - Graph-RAG Medical Reasoning & Diagnostic Engine

MedGraphAI is an intelligent medical reasoning system that leverages a **Neo4j Knowledge Graph**, **SciSpacy Medical Entity Extraction**, **RapidFuzz Synonym Normalization**, and a **Dynamic Question Engine** to assist in symptom-based disease diagnosis and medical reasoning.

---

## 🏗️ Architecture Overview

- **Frontend**: React 18 + TypeScript + Vite + TailwindCSS + Framer Motion
- **Backend API**: FastAPI + Uvicorn + Pydantic
- **Medical NLP**: spaCy + SciSpacy (`en_core_sci_sm`) + RapidFuzz
- **Knowledge Graph**: Neo4j (`Disease` and `Symptom` nodes connected via `HAS_SYMPTOM` weighted edges)

---

## 📋 Prerequisites

Before running the project, ensure you have installed:
- [Python 3.10 or 3.11+](https://www.python.org/downloads/)
- [Node.js 18+ & npm](https://nodejs.org/)
- [Neo4j Desktop](https://neo4j.com/download/) or a running Neo4j Instance (Local / Docker / AuraDB)

---

## ⚙️ Environment Setup (`.env`)

Create a `.env` file in the root directory (`medgraph-ai/.env`) with your Neo4j database credentials:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_secure_password
```

---

## 📦 Installation

### 1. Python Environment Setup

```bash
# Clone the repository
git clone https://github.com/heynameisabhi/MedGraphRAG.git
cd medgraph-ai

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

---

## 🗄️ Creating Nodes & Relationships in Neo4j

MedGraphAI requires a populating Knowledge Graph in Neo4j built from medical dataset CSVs located in the `csv/` directory:
- `csv/diseases.csv`
- `csv/symptoms.csv`
- `csv/relationships.csv`

### Method 1: Automated Python Import Script (Recommended)

Run the included automated import script to create constraints, `Disease` nodes, `Symptom` nodes, and `HAS_SYMPTOM` weighted relationships:

```bash
python scripts/import_graph_data.py
```

---

### Method 2: Manual Cypher Import via Neo4j Browser / Cypher Shell

If you prefer importing directly into Neo4j using Cypher, copy `diseases.csv`, `symptoms.csv`, and `relationships.csv` into your Neo4j instance's `import/` directory and execute the following Cypher scripts:

#### Step 1: Create Constraints and Indexes
```cypher
CREATE CONSTRAINT disease_name_unique IF NOT EXISTS
FOR (d:Disease) REQUIRE d.name IS UNIQUE;

CREATE CONSTRAINT symptom_name_unique IF NOT EXISTS
FOR (s:Symptom) REQUIRE s.name IS UNIQUE;
```

#### Step 2: Load Disease Nodes
```cypher
LOAD CSV WITH HEADERS FROM 'file:///diseases.csv' AS row
MERGE (d:Disease {name: trim(row.name)})
ON CREATE SET d.id = toInteger(row.id);
```

#### Step 3: Load Symptom Nodes
```cypher
LOAD CSV WITH HEADERS FROM 'file:///symptoms.csv' AS row
MERGE (s:Symptom {name: trim(row.name)})
ON CREATE SET s.id = toInteger(row.id);
```

#### Step 4: Load HAS_SYMPTOM Relationships
```cypher
LOAD CSV WITH HEADERS FROM 'file:///relationships.csv' AS row
MATCH (d:Disease {name: trim(row.`MeSH Disease Term`)})
MATCH (s:Symptom {name: trim(row.`MeSH Symptom Term`)})
MERGE (d)-[r:HAS_SYMPTOM]->(s)
SET r.`PubMed occurrence` = toFloat(row.`PubMed occurrence`),
    r.`TFIDF score` = toFloat(row.`TFIDF score`);
```

---

### 🔍 Verifying the Graph Setup

In Neo4j Browser, execute the following queries to verify node and relationship counts:

```cypher
// Check node counts
MATCH (d:Disease) RETURN count(d) AS TotalDiseases;
MATCH (s:Symptom) RETURN count(s) AS TotalSymptoms;

// Check relationship counts
MATCH ()-[r:HAS_SYMPTOM]->() RETURN count(r) AS TotalRelationships;

// Sample query: Retrieve top symptoms for a disease
MATCH (d:Disease {name: "COVID-19"})-[r:HAS_SYMPTOM]->(s:Symptom)
RETURN s.name, r.`TFIDF score`
ORDER BY r.`TFIDF score` DESC
LIMIT 10;
```

---

## 🚀 Running the Application

### 1. Launch FastAPI Backend

Start the backend server on `http://localhost:8000`:

```bash
python app/main.py
```
*Or using uvicorn directly:*
```bash
uvicorn api.main:app --reload --port 8000
```

Access Interactive API Documentation (Swagger UI) at:
👉 **[http://localhost:8000/docs](http://localhost:8000/docs)**

---

### 2. Launch React Frontend

In a separate terminal window, start the frontend development server:

```bash
cd frontend
npm run dev
```

Open your browser at **[http://localhost:5173](http://localhost:5173)** to interact with the MedGraphAI Web Interface.

---

## 📁 Repository Structure

```text
medgraph-ai/
├── app/                      # Backend Core & API
│   ├── api/                  # FastAPI routes & endpoints
│   ├── diagnosis/            # Orchestration engine & disease ranking
│   ├── graph/                # Neo4j connection & Cypher queries
│   ├── nlp/                  # SciSpacy entity extractor & synonym matcher
│   ├── reasoning/            # Dynamic question selector & context builder
│   └── main.py               # Main API server entry point
├── csv/                      # Dataset CSV files
│   ├── diseases.csv
│   ├── symptoms.csv
│   ├── relationships.csv
│   └── mesh_symptom_disease.csv
├── frontend/                 # Vite + React 18 + Tailwind UI
│   ├── src/                  # Components, pages, & services
│   ├── package.json
│   └── vite.config.ts
├── phase_mdFiles/            # Architecture phase design documentation
├── scripts/                  # Helper & import scripts
│   ├── import_graph_data.py  # Neo4j graph data loader
│   └── export_symptoms.py
├── .env                      # Local environment configuration
├── .gitignore                # Git ignore configuration
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## 📄 License

This project is licensed under the MIT License.
