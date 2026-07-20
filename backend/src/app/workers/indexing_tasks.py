"""Celery tasks for embedding generation and Qdrant indexing.

Stubbed in Phase 1/2 — implemented in Phase 4 (claim extraction & evidence
retrieval / semantic search with Qdrant).
"""

from app.infrastructure.messaging.celery_app import celery_app


@celery_app.task(name="indexing.ping")  # type: ignore[untyped-decorator]
def ping() -> str:
    return "pong"
