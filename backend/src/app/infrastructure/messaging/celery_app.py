"""Celery application entry point for background jobs — article ingestion,
OCR, embedding/indexing, and evidence retrieval (Phase 3+) run as tasks here."""

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "fake_news_detector",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.ingestion_tasks",
        "app.workers.indexing_tasks",
        "app.workers.verification_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=15 * 60,
    task_soft_time_limit=10 * 60,
    worker_prefetch_multiplier=1,
    result_expires=3600,
)
