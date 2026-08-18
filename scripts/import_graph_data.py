"""
scripts/import_graph_data.py
============================
Imports medical knowledge graph data (Diseases, Symptoms, and HAS_SYMPTOM relationships)
from local CSV files into Neo4j.

Usage:
    python scripts/import_graph_data.py
"""

import sys
import os
import csv
from pathlib import Path
from dotenv import load_dotenv

# Ensure root project directory is in python path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

load_dotenv()

from app.graph.connection import Neo4jConnection

CSV_DIR = ROOT_DIR / "csv"
DISEASES_CSV = CSV_DIR / "diseases.csv"
SYMPTOMS_CSV = CSV_DIR / "symptoms.csv"
RELATIONSHIPS_CSV = CSV_DIR / "relationships.csv"

def create_constraints(db: Neo4jConnection):
    print("Creating constraints and indexes...")
    db.execute_query("CREATE CONSTRAINT IF NOT EXISTS FOR (d:Disease) REQUIRE d.name IS UNIQUE")
    db.execute_query("CREATE CONSTRAINT IF NOT EXISTS FOR (s:Symptom) REQUIRE s.name IS UNIQUE")
    print("Constraints verified.")

def import_diseases(db: Neo4jConnection):
    if not DISEASES_CSV.exists():
        print(f"File not found: {DISEASES_CSV}")
        return
    print("Importing diseases...")
    batch = []
    count = 0
    with open(DISEASES_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append({"id": int(row["id"]), "name": row["name"].strip()})
            if len(batch) >= 1000:
                _insert_diseases_batch(db, batch)
                count += len(batch)
                batch = []
        if batch:
            _insert_diseases_batch(db, batch)
            count += len(batch)
    print(f"Successfully imported {count} Disease nodes.")

def _insert_diseases_batch(db: Neo4jConnection, batch):
    query = """
    UNWIND $batch AS item
    MERGE (d:Disease {name: item.name})
    ON CREATE SET d.id = item.id
    """
    db.execute_query(query, {"batch": batch})

def import_symptoms(db: Neo4jConnection):
    if not SYMPTOMS_CSV.exists():
        print(f"File not found: {SYMPTOMS_CSV}")
        return
    print("Importing symptoms...")
    batch = []
    count = 0
    with open(SYMPTOMS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append({"id": int(row["id"]), "name": row["name"].strip()})
            if len(batch) >= 1000:
                _insert_symptoms_batch(db, batch)
                count += len(batch)
                batch = []
        if batch:
            _insert_symptoms_batch(db, batch)
            count += len(batch)
    print(f"Successfully imported {count} Symptom nodes.")

def _insert_symptoms_batch(db: Neo4jConnection, batch):
    query = """
    UNWIND $batch AS item
    MERGE (s:Symptom {name: item.name})
    ON CREATE SET s.id = item.id
    """
    db.execute_query(query, {"batch": batch})

def import_relationships(db: Neo4jConnection):
    if not RELATIONSHIPS_CSV.exists():
        print(f"File not found: {RELATIONSHIPS_CSV}")
        return
    print("Importing HAS_SYMPTOM relationships (this may take a minute)...")
    batch = []
    count = 0
    with open(RELATIONSHIPS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                pubmed = float(row.get("PubMed occurrence", 0))
                tfidf = float(row.get("TFIDF score", 0))
            except ValueError:
                pubmed = 0.0
                tfidf = 0.0

            batch.append({
                "disease": row["MeSH Disease Term"].strip(),
                "symptom": row["MeSH Symptom Term"].strip(),
                "pubmed": pubmed,
                "tfidf": tfidf
            })

            if len(batch) >= 2000:
                _insert_relationships_batch(db, batch)
                count += len(batch)
                print(f"  Processed {count} relationships...")
                batch = []

        if batch:
            _insert_relationships_batch(db, batch)
            count += len(batch)

    print(f"Successfully imported {count} HAS_SYMPTOM relationships.")

def _insert_relationships_batch(db: Neo4jConnection, batch):
    query = """
    UNWIND $batch AS item
    MATCH (d:Disease {name: item.disease})
    MATCH (s:Symptom {name: item.symptom})
    MERGE (d)-[r:HAS_SYMPTOM]->(s)
    SET r.`PubMed occurrence` = item.pubmed,
        r.`TFIDF score` = item.tfidf
    """
    db.execute_query(query, {"batch": batch})

def main():
    print("Connecting to Neo4j database...")
    db = Neo4jConnection()
    try:
        create_constraints(db)
        import_diseases(db)
        import_symptoms(db)
        import_relationships(db)
        print("\nNeo4j Knowledge Graph population complete!")
    except Exception as e:
        print(f"\nError populating Neo4j graph: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
