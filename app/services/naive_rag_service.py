"""
app/services/naive_rag_service.py
===================================
Phase 8 + 9 — Naive RAG retrieval and augmented generation pipeline.

Pipeline:
    User Query
        ↓
    EmbeddingService.encode_single(query)   → query vector
        ↓
    FAISS index.search(query_vector, top_k)  → indices + distances
        ↓
    Metadata lookup                          → top-K chunk dicts
        ↓
    Prompt construction (system + context + query)
        ↓
    BioMistralClient.generate(prompt)        → response text

Requires:
    - A pre-built FAISS index at VECTOR_INDEX_PATH
    - A metadata pickle at METADATA_PATH
    Run scripts/create_embeddings.py first.
"""

import os
import sys
import pickle
import math
import numpy as np

try:
    import faiss
except ImportError as exc:
    raise ImportError(
        "faiss-cpu is required.  Run: pip install faiss-cpu"
    ) from exc

# Ensure app dir is on path
_APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

from services.embedding_service import EmbeddingService, get_embedding_service
from llm.biomistral import BioMistralClient


class NaiveRAGService:
    """
    Naive RAG pipeline: embed query → FAISS retrieve → augment prompt → BioMistral.

    Parameters
    ----------
    index_path   : Path to the FAISS .index file.
    metadata_path: Path to the metadata .pkl file.
    embedding_service : EmbeddingService instance.
    biomistral_client : BioMistralClient instance.
    top_k        : Number of chunks to retrieve.
    """

    def __init__(
        self,
        index_path: str,
        metadata_path: str,
        embedding_service: EmbeddingService,
        biomistral_client: BioMistralClient,
        top_k: int = 5,
    ):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.embedding_service = embedding_service
        self.biomistral_client = biomistral_client
        self.top_k = top_k

        self._index: faiss.Index | None = None
        self._metadata: list[dict] | None = None

    # ── Index loading ─────────────────────────────────────────────────────────

    def is_ready(self) -> bool:
        """Return True if both the FAISS index and metadata files exist."""
        return os.path.isfile(self.index_path) and os.path.isfile(self.metadata_path)

    def load(self) -> None:
        """Load FAISS index and metadata from disk (idempotent)."""
        if self._index is not None:
            return  # already loaded

        if not self.is_ready():
            raise FileNotFoundError(
                f"Vector store not found.\n"
                f"  Expected index:    {self.index_path}\n"
                f"  Expected metadata: {self.metadata_path}\n"
                f"Run:  python scripts/create_embeddings.py --histories_dir <path>"
            )

        self._index = faiss.read_index(self.index_path)
        with open(self.metadata_path, "rb") as f:
            self._metadata = pickle.load(f)

    # ── Retrieval ─────────────────────────────────────────────────────────────

    def retrieve(self, query: str) -> list[dict]:
        """
        Embed query and retrieve top-K matching patient history chunks.

        Returns
        -------
        list of dicts, each containing:
            patient_id, chunk_id, source, text, score (L2 distance → similarity)
        """
        self.load()

        query_vec = self.embedding_service.encode_single(query).reshape(1, -1)
        distances, indices = self._index.search(query_vec, self.top_k)

        results: list[dict] = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(self._metadata):
                continue
            chunk = dict(self._metadata[idx])
            # Convert L2 distance to a 0–1 similarity score
            chunk["score"] = round(float(1.0 / (1.0 + math.sqrt(max(dist, 0.0)))), 4)
            chunk["l2_distance"] = round(float(dist), 4)
            results.append(chunk)

        return results

    # ── Augmented generation ──────────────────────────────────────────────────

    def generate(self, query: str) -> dict:
        """
        Run the full Naive RAG pipeline.

        Parameters
        ----------
        query : str
            Free-text medical question.

        Returns
        -------
        dict with keys:
            pipeline          : "naive_rag"
            query             : original query
            retrieved_chunks  : list of retrieved chunk metadata
            response          : LLM text response
            duration_s        : wall-clock seconds
        """
        import time
        t0 = time.time()

        retrieved = self.retrieve(query)
        context_text = self._build_context(retrieved)
        prompt = self._build_prompt(query, context_text)

        response_text, llm_duration = self.biomistral_client.generate(prompt)
        total_duration = time.time() - t0

        # Strip text from retrieved chunks for the API response
        # (keep metadata + score, omit full text to keep payload size down)
        retrieved_summary = [
            {
                "patient_id": c["patient_id"],
                "chunk_id": c["chunk_id"],
                "source": c["source"],
                "score": c["score"],
                "text_preview": c["text"][:300] + ("..." if len(c["text"]) > 300 else ""),
            }
            for c in retrieved
        ]

        return {
            "pipeline": "naive_rag",
            "query": query,
            "retrieved_chunks": retrieved_summary,
            "response": response_text,
            "duration_s": round(total_duration, 3),
        }

    # ── Prompt helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _build_context(chunks: list[dict]) -> str:
        """Concatenate retrieved chunk texts into a readable context block."""
        parts: list[str] = []
        for i, chunk in enumerate(chunks, start=1):
            pid = chunk.get("patient_id", "unknown")
            cid = chunk.get("chunk_id", "?")
            score = chunk.get("score", 0.0)
            text = chunk.get("text", "")
            parts.append(
                f"[Context {i} — Patient {pid}, Chunk {cid}, Similarity {score:.2f}]\n{text}"
            )
        return "\n\n".join(parts)

    @staticmethod
    def _build_prompt(query: str, context: str) -> str:
        """Build the RAG prompt: system instruction + context + user query."""
        return (
            "[INST] You are a medical AI assistant with access to real patient history records.\n\n"
            "Use the provided patient history records as context to inform your clinical assessment. "
            "Reference specific patient cases from the context when they are relevant. "
            "Do not invent patient information that is not present in the provided context.\n\n"
            "Patient History Context:\n"
            "────────────────────────\n"
            f"{context}\n"
            "────────────────────────\n\n"
            f"Patient Query:\n{query}\n\n"
            "Provide a thorough clinical assessment. Structure your response as follows:\n\n"
            "### SUMMARY\n"
            "Summarize the clinical assessment, referencing relevant patient cases from the context.\n\n"
            "### REASONING\n"
            "Explain your clinical reasoning, citing specific evidence from the retrieved patient records "
            "that supports or informs the assessment.\n\n"
            "### RECOMMENDATIONS\n"
            "Suggest next steps for evaluation based on patterns observed in the patient history context.\n\n"
            "### DISCLAIMER\n"
            "Include a standard medical disclaimer.\n"
            "[/INST]"
        )


# ── Singleton factory ─────────────────────────────────────────────────────────

_service: NaiveRAGService | None = None


def get_naive_rag_service(
    index_path: str | None = None,
    metadata_path: str | None = None,
    embedding_model: str = "all-MiniLM-L6-v2",
    top_k: int = 5,
) -> NaiveRAGService:
    """Return (or create) the module-level NaiveRAGService singleton."""
    global _service
    if _service is None:
        # Resolve paths relative to the project root
        _root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _index_path = index_path or os.getenv(
            "VECTOR_INDEX_PATH",
            os.path.join(_root, "vector_store", "patient_history.index"),
        )
        if not os.path.isabs(_index_path):
            _index_path = os.path.normpath(os.path.join(_root, _index_path))

        _meta_path = metadata_path or os.getenv(
            "METADATA_PATH",
            os.path.join(_root, "vector_store", "metadata.pkl"),
        )
        if not os.path.isabs(_meta_path):
            _meta_path = os.path.normpath(os.path.join(_root, _meta_path))
        _top_k = int(os.getenv("TOP_K", str(top_k)))
        _embedding_model = os.getenv("EMBEDDING_MODEL", embedding_model)

        _service = NaiveRAGService(
            index_path=_index_path,
            metadata_path=_meta_path,
            embedding_service=get_embedding_service(_embedding_model),
            biomistral_client=BioMistralClient(),
            top_k=_top_k,
        )
    return _service
