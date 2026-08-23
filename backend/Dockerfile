# ==============================================================================
# InsightAI Backend Dockerfile (Optimized for Render & Containerized Deployments)
# ==============================================================================
FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8000

WORKDIR /app

# Install minimal OS dependencies required for psycopg2 and healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------------------------
# Dependency Caching Layer:
# Only reinstall dependencies when requirements.txt changes
# ------------------------------------------------------------------------------
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/backend/requirements.txt

# ------------------------------------------------------------------------------
# Application Source Layer
# ------------------------------------------------------------------------------
COPY backend /app/backend
COPY mlflow /app/mlflow

# Create necessary runtime directories
RUN mkdir -p /app/backend/uploads /app/backend/database /app/backend/chroma_db /app/mlflow

# Expose standard port (overridden dynamically by Render via $PORT)
EXPOSE 8000

# Healthcheck for container orchestration platforms
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/api/health || exit 1

# Start Uvicorn with dynamic $PORT support for Render
CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
