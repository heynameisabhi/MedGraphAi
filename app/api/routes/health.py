"""
api/routes/health.py
====================
Health check router for MedGraphAI API v1.
"""

from fastapi import APIRouter
from api.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check():
    """
    Health Check Endpoint.
    """
    return HealthResponse(status="healthy")
