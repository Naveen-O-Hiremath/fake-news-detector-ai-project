"""Live-Postgres test for the Celery verification task's DB-writing logic.

Runs the actual `_verify_article` async unit of work against a real,
migrated database — the fast/fake-repo tier can't exercise this because the
function constructs its own session from `AsyncSessionLocal` rather than
taking an injected repository (see `workers/verification_tasks.py`). Only
the Gemini network call is mocked; everything else is real.

Skipped unless `TEST_DATABASE_URL` is set — see
tests/integration/test_repository_postgres.py for the same convention.
"""

import os
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.domain.entities.user import User
from app.domain.entities.verification_report import EvidenceSource, ExtractedClaim
from app.domain.enums import ArticleStatus, SourceType, Verdict
from app.infrastructure.ai.fact_check_service import FactCheckError, FactCheckResult
from app.infrastructure.repositories.sqlalchemy_article_repository import (
    SqlAlchemyArticleRepository,
)
from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository
from app.infrastructure.repositories.sqlalchemy_verification_report_repository import (
    SqlAlchemyVerificationReportRepository,
)
from app.workers.verification_tasks import _verify_article
from tests.integration.test_repository_postgres import _run_alembic

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL,
    reason="TEST_DATABASE_URL not set — skipping live Postgres integration tests",
)


@pytest.fixture
async def session():  # type: ignore[no-untyped-def]
    import asyncio

    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _run_alembic, "upgrade")

    engine = create_async_engine(TEST_DATABASE_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as s:
        yield s
    await engine.dispose()

    await loop.run_in_executor(None, _run_alembic, "downgrade")


async def _create_user_and_article(session):  # type: ignore[no-untyped-def]
    from app.domain.entities.article import Article

    user = await SqlAlchemyUserRepository(session).create(
        User(email="verify-task@example.com", hashed_password="hashed", full_name="Verify Task")
    )
    article = await SqlAlchemyArticleRepository(session).create(
        Article(submitted_by_id=user.id, source_type=SourceType.TEXT, raw_text="The sky is green.")
    )
    await session.commit()
    return article


@pytest.mark.asyncio
async def test_verify_article_success_writes_report_and_marks_verified(session) -> None:  # type: ignore[no-untyped-def]
    article = await _create_user_and_article(session)

    fake_result = FactCheckResult(
        claims=[
            ExtractedClaim(text="The sky is green", assessment="unsupported", reasoning="It's blue")
        ],
        verdict=Verdict.FALSE,
        confidence_score=0.97,
        explanation="Contradicts basic atmospheric science.",
        sources=[EvidenceSource(url="https://nasa.gov/sky", title="nasa.gov")],
    )

    with patch(
        "app.workers.verification_tasks.run_fact_check", new=AsyncMock(return_value=fake_result)
    ):
        await _verify_article(article.id, database_url=TEST_DATABASE_URL)

    articles = SqlAlchemyArticleRepository(session)
    reports = SqlAlchemyVerificationReportRepository(session)

    updated = await articles.get_by_id(article.id)
    assert updated is not None
    assert updated.status == ArticleStatus.VERIFIED
    assert updated.error_message is None

    report = await reports.get_by_article_id(article.id)
    assert report is not None
    assert report.verdict == Verdict.FALSE
    assert report.confidence_score == 0.97
    assert report.sources[0].url == "https://nasa.gov/sky"


@pytest.mark.asyncio
async def test_verify_article_failure_marks_article_failed(session) -> None:  # type: ignore[no-untyped-def]
    article = await _create_user_and_article(session)

    with patch(
        "app.workers.verification_tasks.run_fact_check",
        new=AsyncMock(side_effect=FactCheckError("upstream exploded")),
    ):
        await _verify_article(article.id, database_url=TEST_DATABASE_URL)

    articles = SqlAlchemyArticleRepository(session)
    reports = SqlAlchemyVerificationReportRepository(session)

    updated = await articles.get_by_id(article.id)
    assert updated is not None
    assert updated.status == ArticleStatus.FAILED
    assert updated.error_message is not None
    assert "upstream exploded" in updated.error_message

    assert await reports.get_by_article_id(article.id) is None
