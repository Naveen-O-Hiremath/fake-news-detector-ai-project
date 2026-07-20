"""Celery tasks for article/document ingestion (URL fetch, OCR, cleanup).

Stubbed in Phase 1/2 — implemented in Phase 3 (article ingestion &
preprocessing). Kept here now so `celery_app` has a stable task registry to
import and the worker container boots cleanly from the first `docker compose up`.
"""

from app.infrastructure.messaging.celery_app import celery_app


@celery_app.task(name="ingestion.ping")  # type: ignore[untyped-decorator]
def ping() -> str:
    return "pong"
