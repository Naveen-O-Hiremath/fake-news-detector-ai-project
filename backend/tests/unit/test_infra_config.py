"""Unit-level checks for infra wiring that don't require a live Postgres/Redis
connection: config propagation and failure-path handling. The happy paths for
`SqlAlchemyUserRepository` and live DB/Redis connectivity are exercised by the
integration suite (`tests/integration/test_repository_*`) against real
service containers in CI — see docs/testing-strategy.md.
"""

from unittest.mock import AsyncMock, patch

import pytest

from app.infrastructure.cache.redis_client import check_redis_connection, get_redis
from app.infrastructure.database.session import check_db_connection
from app.infrastructure.messaging.celery_app import celery_app


def test_celery_app_configured_from_settings() -> None:
    assert celery_app.main == "fake_news_detector"
    assert celery_app.conf.task_serializer == "json"
    assert celery_app.conf.timezone == "UTC"
    assert celery_app.conf.task_track_started is True


def test_get_redis_returns_client_without_connecting() -> None:
    client = get_redis()
    assert client is not None


@pytest.mark.asyncio
async def test_check_redis_connection_returns_false_on_error() -> None:
    with patch(
        "app.infrastructure.cache.redis_client.get_redis",
        side_effect=ConnectionError("refused"),
    ):
        assert await check_redis_connection() is False


@pytest.mark.asyncio
async def test_check_redis_connection_returns_true_when_reachable() -> None:
    mock_client = AsyncMock()
    mock_client.ping.return_value = True
    with patch("app.infrastructure.cache.redis_client.get_redis", return_value=mock_client):
        assert await check_redis_connection() is True


@pytest.mark.asyncio
async def test_check_db_connection_returns_false_on_error() -> None:
    broken_engine = AsyncMock()
    broken_engine.connect.side_effect = OSError("refused")
    with patch("app.infrastructure.database.session.engine", broken_engine):
        assert await check_db_connection() is False
