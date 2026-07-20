"""Smoke tests for the placeholder Celery tasks — calling `.run()` executes
the task body synchronously with no broker required, verifying the tasks are
registered and importable ahead of their real Phase 3-5 implementations."""

from app.workers.indexing_tasks import ping as indexing_ping
from app.workers.ingestion_tasks import ping as ingestion_ping
from app.workers.verification_tasks import ping as verification_ping


def test_ingestion_ping_task() -> None:
    assert ingestion_ping.run() == "pong"


def test_indexing_ping_task() -> None:
    assert indexing_ping.run() == "pong"


def test_verification_ping_task() -> None:
    assert verification_ping.run() == "pong"
