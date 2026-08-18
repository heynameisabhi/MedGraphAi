"""
scripts/create_embeddings.py
============================
Phase 4 + 5 + 6 — Chunk patient-history documents, generate embeddings,
and build a FAISS index.

Usage:
    python scripts/create_embeddings.py \
        --histories_dir data/mimic/patient_histories \
        --out_dir vector_store \
        [--model all-MiniLM-L6-v2] \
        [--chunk_size 600] \
        [--overlap 75]

Outputs:
    vector_store/patient_history.index   — FAISS flat L2 index
    vector_store/metadata.pkl            — list of chunk dicts with patient_id, chunk_id, source, text
"""

import os
import sys
import argparse
import pickle
from pathlib import Path

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    print("ERROR: sentence-transformers not installed.  Run: pip install sentence-transformers")
    sys.exit(1)

try:
    import faiss
    import numpy as np
except ImportError:
    print("ERROR: faiss-cpu or numpy not installed.  Run: pip install faiss-cpu numpy")
    sys.exit(1)


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build FAISS vector index from patient history files.")
    p.add_argument("--histories_dir", default="data/mimic/patient_histories",
                   help="Directory containing patient_*.txt files.")
    p.add_argument("--out_dir", default="vector_store",
                   help="Output directory for FAISS index and metadata.")
    p.add_argument("--model", default="all-MiniLM-L6-v2",
                   help="Sentence-Transformers model name.")
    p.add_argument("--chunk_size", type=int, default=600,
                   help="Approximate characters per chunk (≈150 words ≈ 500-600 tokens for this model).")
    p.add_argument("--overlap", type=int, default=75,
                   help="Overlap characters between consecutive chunks.")
    return p.parse_args()


# ── Chunking ──────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text into overlapping chunks by character count."""
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def extract_patient_id(filename: str) -> str:
    """Extract patient ID from filenames like patient_000042.txt → 000042."""
    stem = Path(filename).stem          # patient_000042
    parts = stem.split("_", 1)
    return parts[1] if len(parts) > 1 else stem


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()
    histories_dir = Path(args.histories_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Collect history files
    txt_files = sorted(histories_dir.glob("patient_*.txt"))
    if not txt_files:
        print(f"ERROR: No patient_*.txt files found in {histories_dir}")
        sys.exit(1)
    print(f"Found {len(txt_files)} patient history files.\n")

    # Load embedding model
    print(f"Loading embedding model: {args.model}")
    model = SentenceTransformer(args.model)
    dim = model.get_sentence_embedding_dimension()
    print(f"Embedding dimension: {dim}\n")

    # Chunk all documents
    print("Chunking patient histories...")
    all_chunks: list[dict] = []
    for fpath in txt_files:
        patient_id = extract_patient_id(fpath.name)
        text = fpath.read_text(encoding="utf-8")
        chunks = chunk_text(text, args.chunk_size, args.overlap)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "patient_id": patient_id,
                "chunk_id": i,
                "source": fpath.name,
                "text": chunk,
            })

    print(f"Total chunks created: {len(all_chunks)}\n")

    # Generate embeddings
    print("Generating embeddings...")
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, batch_size=64, show_progress_bar=True, convert_to_numpy=True)
    embeddings = embeddings.astype(np.float32)
    print(f"Embeddings shape: {embeddings.shape}\n")

    # Build FAISS index
    print("Building FAISS index (Flat L2)...")
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    print(f"Index contains {index.ntotal} vectors.\n")

    # Save index
    index_path = out_dir / "patient_history.index"
    faiss.write_index(index, str(index_path))
    print(f"Saved FAISS index: {index_path}")

    # Save metadata
    meta_path = out_dir / "metadata.pkl"
    with open(meta_path, "wb") as f:
        pickle.dump(all_chunks, f)
    print(f"Saved metadata:    {meta_path}")

    print("\nDone. Vector store ready.")
    print(f"  Index:    {index_path}")
    print(f"  Metadata: {meta_path}")


if __name__ == "__main__":
    main()
