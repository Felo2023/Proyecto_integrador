# Multi-stage build for production-ready container
FROM python:3.10-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 appuser

# Development stage
FROM base as development
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=appuser:appuser . .
USER appuser
CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Production stage
FROM base as production
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
COPY requirements.txt .
# Install only production dependencies (exclude dev packages)
RUN grep -v "^#\|pytest\|black\|flake8\|isort\|mypy\|pre-commit" requirements.txt > prod_requirements.txt && \
    pip install --no-cache-dir -r prod_requirements.txt

COPY --chown=appuser:appuser src /app/src
COPY --chown=appuser:appuser config /app/config
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
