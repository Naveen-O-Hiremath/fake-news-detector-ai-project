"""Tests the trivial Celery task wrapper (UUID parsing + delegation) with
`_verify_article` mocked. The DB-dependent body of `_verify_article` itself
is tested against a live Postgres in
tests/integration/test_verify_article_task_postgres.py."""

from unittest.mock import AsyncMock, patch
from uuid import UUID

from app.workers.verification_tasks import verify_article_task


def test_verify_article_task_parses_uuid_and_delegates() -> None:
    article_id = "11111111-2222-3333-4444-555555555555"

    with patch(
        "app.workers.verification_tasks._verify_article", new=AsyncMock()
    ) as mock_verify:
        verify_article_task.run(article_id)

    mock_verify.assert_called_once_with(UUID(article_id))
