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
        """Build a symptom assessment prompt for direct BioMistral inference (no patient context)."""
        return (
            "[INST] You are a medical AI assistant performing a preliminary clinical assessment.\n\n"
            "The patient describes the following:\n"
            f"{query}\n\n"
            "Based ONLY on your medical knowledge, provide a thorough clinical assessment. "
            "Analyze the symptoms described, consider possible differential diagnoses, "
            "and provide your medical reasoning.\n\n"
            "Structure your response as follows:\n\n"
            "### SUMMARY\n"
            "Summarize the patient's presentation and the most likely conditions.\n\n"
            "### REASONING\n"
            "Explain your clinical reasoning, what symptom patterns you identified, "
            "and why certain diagnoses are more or less likely.\n\n"
            "### RECOMMENDATIONS\n"
            "Suggest next steps for evaluation (general clinical guidance only).\n\n"
            "### DISCLAIMER\n"
            "Include a standard medical disclaimer.\n"
            "[/INST]"
        )


# Module-level singleton — re-used across requests to avoid reinitialising the client.
_service: BioMistralService | None = None


def get_biomistral_service() -> BioMistralService:
    """Return (or create) the module-level BioMistralService singleton."""
    global _service
    if _service is None:
        _service = BioMistralService()
    return _service
