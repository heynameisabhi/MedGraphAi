FROM python:3.11-slim

# System deps needed for scispacy / nmslib build if a wheel is unavailable
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user required by Hugging Face Spaces
RUN useradd -m -u 1000 user

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/app \
    HOME=/home/user \
    PATH="/home/user/.local/bin:$PATH" \
    HF_HOME=/home/user/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/home/user/.cache/huggingface

WORKDIR /app

# Install CPU-only PyTorch and compatible NumPy first (avoids ~2 GB CUDA download & NumPy 2 ABI errors)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir "numpy==1.26.4" && \
    pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Install project dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "numpy==1.26.4"

# Copy backend code and pre-built FAISS vector store
COPY --chown=user:user app/ ./app/
COPY --chown=user:user vector_store/ ./vector_store/

# Ensure cache directory is writable by non-root user
RUN mkdir -p /home/user/.cache/huggingface && chown -R user:user /home/user/.cache /app

USER user

# Pre-download the embedding model so the first RAG request is fast
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

EXPOSE 7860

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "7860"]
