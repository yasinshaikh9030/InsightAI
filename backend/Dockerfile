# ==============================================================================
# InsightAI Backend Dockerfile
# Build Context: ./backend (Render Root Directory = ./backend)
# ==============================================================================
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8000

WORKDIR /app

# Install OS dependencies for psycopg2 and healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------------------------
# Dependency Caching Layer:
# Context is ./backend, so requirements.txt is at the root of context
# ------------------------------------------------------------------------------
COPY requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/backend/requirements.txt

# ------------------------------------------------------------------------------
# Application Source Layer
# Context is ./backend, copy all backend source into /app/backend/
# ------------------------------------------------------------------------------
COPY . /app/backend

# Create necessary runtime directories
RUN mkdir -p /app/backend/uploads /app/backend/database /app/backend/chroma_db /app/mlflow

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/api/health || exit 1

CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
