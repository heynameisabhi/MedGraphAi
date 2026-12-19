"""
app/services/biomistral_service.py
===================================
Phase 7 — Direct BioMistral Pipeline (no retrieval).

Thin wrapper around the existing BioMistralClient that exposes a simple
`generate(query)` interface for use by both the direct and RAG pipelines.
"""

import sys
import os

# Ensure the app directory is on the path so imports work when this module
# is loaded from different entry points.
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from llm.biomistral import BioMistralClient


class BioMistralService:
    """
    Direct BioMistral inference service (Pipeline A).

    Sends the user query straight to BioMistral with no retrieved context.
    """

    def __init__(self, endpoint: str | None = None, model_name: str | None = None):
        self._client = BioMistralClient(endpoint=endpoint, model_name=model_name)

    # ── Public API ────────────────────────────────────────────────────────────

    def generate(self, query: str) -> dict:
        """
        Generate a direct BioMistral response for the given query.

        Parameters
        ----------
        query : str
            Free-text medical question.

        Returns
        -------
        dict with keys:
            pipeline   : "direct_biomistral"
            query      : original query
            response   : LLM text response
            duration_s : wall-clock seconds
        """
        prompt = self._build_prompt(query)
        response_text, duration = self._client.generate(prompt)

        return {
            "pipeline": "direct_biomistral",
            "query": query,
            "response": response_text,
            "duration_s": round(duration, 3),
        }

    # ── Internal helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _build_prompt(query: str) -> str:
        """Build a plain-prose prompt for direct BioMistral inference (no patient context)."""
        return (
            "You are a clinical assistant. Based only on your medical knowledge, write a clear, "
            "detailed clinical assessment in complete sentences answering the question, including "
            "likely differential diagnoses, clinical reasoning, and recommended next steps for "
            "evaluation, followed by a brief medical disclaimer.\n\n"
            f"Question: {query}"
        )


# Module-level singleton — re-used across requests to avoid reinitialising the client.
_service: BioMistralService | None = None


def get_biomistral_service() -> BioMistralService:
    """Return (or create) the module-level BioMistralService singleton."""
    global _service
    if _service is None:
        _service = BioMistralService()
    return _service
