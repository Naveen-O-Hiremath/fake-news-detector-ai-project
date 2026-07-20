# syntax=docker/dockerfile:1
FROM python:3.13-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
    tesseract-ocr poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml ./

# ---------- dev ----------
FROM base AS dev
RUN pip install --upgrade pip && pip install -e ".[dev]" --no-build-isolation || pip install \
    "fastapi[standard]" uvicorn[standard] pydantic pydantic-settings \
    "sqlalchemy[asyncio]" asyncpg alembic redis "celery[redis]" flower \
    "python-jose[cryptography]" "passlib[argon2]" python-multipart structlog \
    httpx tenacity qdrant-client pytest pytest-asyncio pytest-cov pytest-mock \
    ruff mypy
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "src"]

# ---------- builder (prod deps only) ----------
FROM base AS builder
RUN pip install --upgrade pip && pip install .

# ---------- prod ----------
FROM python:3.13-slim AS prod
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 tesseract-ocr poppler-utils curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash appuser
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health/live || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "src", "--workers", "4"]
