"""
app/services/embedding_service.py
===================================
Phase 5 — Sentence-Transformers embedding wrapper.

Provides a single encode() call that returns a float32 numpy array,
usable both by the indexing script (create_embeddings.py) and the
live RAG query pipeline.
"""

import sys
import os
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError as exc:
    raise ImportError(
        "sentence-transformers is required.  Run: pip install sentence-transformers"
    ) from exc


class EmbeddingService:
    """
    Wrapper around a Sentence-Transformers model.

    Parameters
    ----------
    model_name : str
        Any model name accepted by SentenceTransformer(), e.g. "all-MiniLM-L6-v2".
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model: SentenceTransformer | None = None

    # ── Lazy-load ─────────────────────────────────────────────────────────────

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    @property
    def dimension(self) -> int:
        """Embedding vector dimension for this model."""
        return self.model.get_sentence_embedding_dimension()

    # ── Public API ────────────────────────────────────────────────────────────

    def encode(self, texts: list[str] | str, batch_size: int = 64) -> np.ndarray:
        """
        Encode one or more texts into float32 embedding vectors.

        Parameters
        ----------
        texts : str or list of str
        batch_size : int

        Returns
        -------
        np.ndarray, shape (n_texts, dimension), dtype float32
        """
        if isinstance(texts, str):
            texts = [texts]
        vecs = self.model.encode(texts, batch_size=batch_size, convert_to_numpy=True)
        return vecs.astype(np.float32)

    def encode_single(self, text: str) -> np.ndarray:
        """Convenience: encode one string → 1-D float32 array of shape (dimension,)."""
        return self.encode([text])[0]


# Module-level singleton
_service: EmbeddingService | None = None


def get_embedding_service(model_name: str = "all-MiniLM-L6-v2") -> EmbeddingService:
    """Return (or create) the module-level EmbeddingService singleton."""
    global _service
    if _service is None or _service.model_name != model_name:
        _service = EmbeddingService(model_name)
    return _service
