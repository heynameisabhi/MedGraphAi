import sys
import os

sys.path.insert(0, 'app')
from services.naive_rag_service import get_naive_rag_service

svc = get_naive_rag_service()
print("Is vector store ready?", svc.is_ready())
results = svc.retrieve("What conditions are associated with frequent urination and increased thirst?")
print("Retrieved", len(results), "chunks:\n")
for i, c in enumerate(results, 1):
    print(f"  [{i}] Patient {c['patient_id']} (Chunk {c['chunk_id']}) — Score: {c['score']}")
    print(f"      Preview: {c['text'][:120]}...\n")
