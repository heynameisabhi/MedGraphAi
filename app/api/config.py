"""
api/config.py
=============
Central configuration settings for MedGraphAI FastAPI backend.
"""

import os
from pydantic import BaseModel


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


settings = Settings()
