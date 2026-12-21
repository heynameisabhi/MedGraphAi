"""
app/api/routes/rag.py
=====================
Phase 10 — Unified RAG comparison API endpoints.

Endpoints:
    GET  /api/v1/rag/status       — reports whether the vector store is loaded
    POST /api/v1/rag/compare      — runs both pipelines and returns a side-by-side comparison
    POST /api/v1/rag/direct       — direct BioMistral only
    POST /api/v1/rag/retrieve     — Naive RAG only (with retrieval)
"""

import sys
import os

from fastapi import APIRouter, HTTPException, status

# Ensure the app dir is on sys.path for service imports
_APP_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from api.schemas import (
    RAGCompareRequest,
    RAGCompareResponse,
    RAGStatusResponse,
)
from services.biomistral_service import get_biomistral_service
from services.naive_rag_service import get_naive_rag_service
from services.emergency_detector import detect_emergency

router = APIRouter(prefix="/rag", tags=["Naive RAG"])


# ── Status endpoint ───────────────────────────────────────────────────────────

@router.get("/status", response_model=RAGStatusResponse)
def rag_status():
    """
    Check whether the FAISS vector store is built and ready.
    Run `python scripts/create_embeddings.py` first if not ready.
    """
    rag_svc = get_naive_rag_service()
    ready = rag_svc.is_ready()
    return RAGStatusResponse(
        ready=ready,
        message=(
            "Vector store loaded and ready."
            if ready
            else (
                "Vector store not found. "
                "Run: python scripts/download_mimic.py, "
                "python scripts/prepare_patient_histories.py --mimic_dir <path>, "
                "python scripts/create_embeddings.py"
            )
        ),
        index_path=rag_svc.index_path,
        metadata_path=rag_svc.metadata_path,
    )


# ── Compare endpoint ──────────────────────────────────────────────────────────

@router.post("/compare", response_model=RAGCompareResponse, status_code=status.HTTP_200_OK)
def compare_pipelines(payload: RAGCompareRequest):
    """
    Run the same query through both pipelines and return a side-by-side comparison.

        Pipeline A: Query → BioMistral → direct_response
        Pipeline B: Query → Embed → FAISS → Context → BioMistral → rag_response
    """
    query = payload.query.strip()
    if not query:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query cannot be empty.",
        )

    # Pipeline B — Naive RAG (runs first to warm up the Ollama model on Colab GPU)
    rag_svc = get_naive_rag_service()
    if not rag_svc.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Naive RAG vector store is not built. "
                "Run the data preparation scripts first. "
                "Check GET /api/v1/rag/status for details."
            ),
        )
    try:
        rag_result = rag_svc.generate(query)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Naive RAG pipeline failed: {exc}",
        )

    # Pipeline A — Direct BioMistral (runs second on the now-warm model)
    direct_svc = get_biomistral_service()
    try:
        direct_result = direct_svc.generate(query)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Direct BioMistral pipeline failed: {exc}",
        )

    emergency = detect_emergency(text=query)

    return RAGCompareResponse(
        query=query,
        direct_response=direct_result["response"],
        direct_duration_s=direct_result["duration_s"],
        rag_response=rag_result["response"],
        rag_duration_s=rag_result["duration_s"],
        retrieved_context=rag_result["retrieved_chunks"],
        emergencyWarning=emergency,
    )


# ── Direct-only endpoint ──────────────────────────────────────────────────────

@router.post("/direct", status_code=status.HTTP_200_OK)
def direct_biomistral(payload: RAGCompareRequest):
    """
    Pipeline A only: Direct BioMistral inference with no retrieval.
    """
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query cannot be empty.")

    svc = get_biomistral_service()
    try:
        result = svc.generate(query)
        result["emergencyWarning"] = detect_emergency(text=query)
        return result
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )


# ── RAG-only endpoint ─────────────────────────────────────────────────────────

@router.post("/retrieve", status_code=status.HTTP_200_OK)
def naive_rag(payload: RAGCompareRequest):
    """
    Pipeline B only: Naive RAG — retrieve patient context then generate.
    """
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query cannot be empty.")

    svc = get_naive_rag_service()
    if not svc.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Vector store not ready. Run data preparation scripts.",
        )
    try:
        result = svc.generate(query)
        result["emergencyWarning"] = detect_emergency(text=query)
        return result
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )
