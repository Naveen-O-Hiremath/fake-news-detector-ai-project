from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.application.use_cases.articles.get_dashboard_stats import GetDashboardStatsUseCase
from app.domain.entities.article import Article
from app.domain.entities.verification_report import VerificationReport
from app.domain.enums import ArticleStatus, SourceType, Verdict
from tests.fakes import FakeArticleRepository, FakeVerificationReportRepository


async def _seed_verified_article(
    articles: FakeArticleRepository,
    reports: FakeVerificationReportRepository,
    *,
    submitter_id,
    verdict: Verdict,
    created_at: datetime,
) -> None:
    article = await articles.create(
        Article(
            submitted_by_id=submitter_id,
            source_type=SourceType.TEXT,
            raw_text="claim",
            status=ArticleStatus.VERIFIED,
        )
    )
    await reports.create(
        VerificationReport(
            article_id=article.id,
            verdict=verdict,
            confidence_score=0.9,
            explanation="explanation",
            created_at=created_at,
        )
    )


@pytest.mark.asyncio
async def test_dashboard_stats_counts_by_status_and_verdict() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()
    now = datetime.now(UTC)

    await _seed_verified_article(
        articles, reports, submitter_id=user_id, verdict=Verdict.TRUE, created_at=now
    )
    await _seed_verified_article(
        articles, reports, submitter_id=user_id, verdict=Verdict.FALSE, created_at=now
    )
    await articles.create(
        Article(submitted_by_id=user_id, source_type=SourceType.TEXT, raw_text="pending")
    )

    stats = await GetDashboardStatsUseCase(articles, reports).execute(user_id)

    assert stats.total_articles == 3
    assert stats.verified_count == 1
    assert stats.flagged_count == 1
    assert stats.pending_count == 1
    distribution = {v.verdict: v.count for v in stats.verdict_distribution}
    assert distribution[Verdict.TRUE] == 1
    assert distribution[Verdict.FALSE] == 1
    assert distribution[Verdict.MIXED] == 0


@pytest.mark.asyncio
async def test_dashboard_stats_only_counts_own_articles() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()
    other_user_id = uuid4()
    now = datetime.now(UTC)

    await _seed_verified_article(
        articles, reports, submitter_id=user_id, verdict=Verdict.TRUE, created_at=now
    )
    await _seed_verified_article(
        articles, reports, submitter_id=other_user_id, verdict=Verdict.FALSE, created_at=now
    )

    stats = await GetDashboardStatsUseCase(articles, reports).execute(user_id)

    assert stats.total_articles == 1
    assert stats.verified_count == 1
    assert stats.flagged_count == 0


@pytest.mark.asyncio
async def test_dashboard_stats_daily_volume_covers_full_range_and_buckets_by_day() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    user_id = uuid4()
    today = datetime.now(UTC)
    ten_days_ago = today - timedelta(days=10)

    await _seed_verified_article(
        articles, reports, submitter_id=user_id, verdict=Verdict.TRUE, created_at=today
    )
    await _seed_verified_article(
        articles, reports, submitter_id=user_id, verdict=Verdict.FALSE, created_at=ten_days_ago
    )

    stats = await GetDashboardStatsUseCase(articles, reports).execute(user_id, volume_days=14)

    assert len(stats.daily_volume) == 14
    by_date = {p.date: p for p in stats.daily_volume}
    assert by_date[today.date().isoformat()].verified == 1
    assert by_date[ten_days_ago.date().isoformat()].flagged == 1
    dates = [p.date for p in stats.daily_volume]
    assert dates == sorted(dates)


@pytest.mark.asyncio
async def test_dashboard_stats_empty_for_new_user() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()

    stats = await GetDashboardStatsUseCase(articles, reports).execute(uuid4())

    assert stats.total_articles == 0
    assert stats.verified_count == 0
    assert stats.flagged_count == 0
    assert stats.pending_count == 0
    assert all(v.count == 0 for v in stats.verdict_distribution)
    assert len(stats.daily_volume) == 14
