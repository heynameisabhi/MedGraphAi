"""
api/config.py
=============
Central configuration settings for MedGraphAI FastAPI backend.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


class Settings(BaseModel):
    PROJECT_NAME: str = "MedGraphAI REST API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database configuration
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "Ak08@112005")

    # LLM configuration
    BIOMISTRAL_ENDPOINT: str = os.getenv("BIOMISTRAL_ENDPOINT", "http://localhost:11434/api/generate")
    BIOMISTRAL_MODEL: str = os.getenv("BIOMISTRAL_MODEL", "hf.co/BioMistral/BioMistral-7B-GGUF")

    # Naive RAG configuration
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    TOP_K: int = int(os.getenv("TOP_K", "2"))
    VECTOR_INDEX_PATH: str = os.getenv("VECTOR_INDEX_PATH", "vector_store/patient_history.index")
    METADATA_PATH: str = os.getenv("METADATA_PATH", "vector_store/metadata.pkl")


settings = Settings()
