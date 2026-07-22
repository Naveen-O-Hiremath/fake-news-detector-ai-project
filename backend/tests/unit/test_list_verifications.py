from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.application.use_cases.articles.list_verifications import ListVerificationsUseCase
from app.domain.entities.article import Article
from app.domain.entities.verification_report import VerificationReport
from app.domain.enums import ArticleStatus, SourceType, Verdict
from tests.fakes import FakeArticleRepository, FakeVerificationReportRepository


@pytest.mark.asyncio
async def test_list_verifications_returns_only_verified_with_reports_newest_first() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()
    now = datetime.now(UTC)

    older = await articles.create(
        Article(
            submitted_by_id=user_id,
            source_type=SourceType.TEXT,
            raw_text="older",
            status=ArticleStatus.VERIFIED,
        )
    )
    await reports.create(
        VerificationReport(
            article_id=older.id,
            verdict=Verdict.TRUE,
            confidence_score=0.8,
            explanation="ok",
            created_at=now - timedelta(hours=1),
        )
    )

    newer = await articles.create(
        Article(
            submitted_by_id=user_id,
            source_type=SourceType.TEXT,
            raw_text="newer",
            status=ArticleStatus.VERIFIED,
        )
    )
    await reports.create(
        VerificationReport(
            article_id=newer.id,
            verdict=Verdict.FALSE,
            confidence_score=0.9,
            explanation="ok",
            created_at=now,
        )
    )

    await articles.create(
        Article(
            submitted_by_id=user_id,
            source_type=SourceType.TEXT,
            raw_text="pending",
            status=ArticleStatus.PENDING,
        )
    )

    records = await ListVerificationsUseCase(articles, reports).execute(user_id)

    assert len(records) == 2
    assert records[0].article.id == newer.id
    assert records[1].article.id == older.id


@pytest.mark.asyncio
async def test_list_verifications_respects_offset_and_limit() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()

    for i in range(5):
        article = await articles.create(
            Article(
                submitted_by_id=user_id,
                source_type=SourceType.TEXT,
                raw_text=f"item {i}",
                status=ArticleStatus.VERIFIED,
            )
        )
        await reports.create(
            VerificationReport(
                article_id=article.id,
                verdict=Verdict.TRUE,
                confidence_score=0.5,
                explanation="ok",
                created_at=datetime.now(UTC) + timedelta(seconds=i),
            )
        )

    records = await ListVerificationsUseCase(articles, reports).execute(user_id, offset=1, limit=2)

    assert len(records) == 2


@pytest.mark.asyncio
async def test_list_verifications_excludes_other_users() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()
    other_id = uuid4()

    article = await articles.create(
        Article(
            submitted_by_id=other_id,
            source_type=SourceType.TEXT,
            raw_text="not mine",
            status=ArticleStatus.VERIFIED,
        )
    )
    await reports.create(
        VerificationReport(
            article_id=article.id, verdict=Verdict.TRUE, confidence_score=0.5, explanation="ok"
        )
    )

    records = await ListVerificationsUseCase(articles, reports).execute(user_id)

    assert records == []
