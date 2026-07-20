"""Celery tasks driving the multi-agent verification pipeline end-to-end.

Stubbed in Phase 1/2 — implemented in Phase 5 (verification engine &
reporting), orchestrating the LangGraph/Pydantic-AI agent workflow.
"""

from app.infrastructure.messaging.celery_app import celery_app


@celery_app.task(name="verification.ping")  # type: ignore[untyped-decorator]
def ping() -> str:
    return "pong"
