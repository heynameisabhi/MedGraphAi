"""
api/dependencies.py
===================
FastAPI Dependency Injection functions.
"""

from fastapi import HTTPException, Path, status
from api.session_store import session_store, SessionStore
from diagnosis.orchestrator import DiagnosisOrchestrator
from llm.client import LLMClient


def get_session_store() -> SessionStore:
    """Dependency provider for SessionStore."""
    return session_store


def get_llm_client() -> LLMClient:
    """Dependency provider for LLMClient."""
    return LLMClient()


def get_orchestrator_for_session(
    session_id: str = Path(..., description="Active session ID")
) -> DiagnosisOrchestrator:
    """
    Dependency that retrieves and validates a active DiagnosisOrchestrator.
    Raises HTTP 404 if session ID does not exist.
    """
    orch = session_store.get_session(session_id)
    if not orch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found or has expired."
        )
    return orch
