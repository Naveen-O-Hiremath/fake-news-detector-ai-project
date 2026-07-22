from uuid import uuid4

import pytest

from app.application.use_cases.articles.get_article import GetArticleUseCase
from app.application.use_cases.articles.list_articles import ListArticlesUseCase
from app.core.exceptions import NotFoundError
from app.domain.entities.article import Article
from app.domain.entities.verification_report import (
    EvidenceSource,
    ExtractedClaim,
    VerificationReport,
)
from app.domain.enums import ArticleStatus, SourceType, Verdict
from tests.fakes import FakeArticleRepository, FakeVerificationReportRepository


@pytest.mark.asyncio
async def test_get_article_without_report_returns_none_report() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    article = await articles.create(
        Article(submitted_by_id=uuid4(), source_type=SourceType.TEXT, raw_text="claim text")
    )

    result = await GetArticleUseCase(articles, reports).execute(article.id)

    assert result.article.id == article.id
    assert result.report is None


@pytest.mark.asyncio
async def test_get_article_with_report_returns_verdict() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()
    article = await articles.create(
        Article(
            submitted_by_id=uuid4(),
            source_type=SourceType.TEXT,
            raw_text="claim text",
            status=ArticleStatus.VERIFIED,
        )
    )
    await reports.create(
        VerificationReport(
            article_id=article.id,
            verdict=Verdict.FALSE,
            confidence_score=0.9,
            explanation="No credible evidence supports this claim.",
            claims=[
                ExtractedClaim(text="claim text", assessment="unsupported", reasoning="no evidence")
            ],
            sources=[EvidenceSource(url="https://example.com", title="Example")],
        )
    )

    result = await GetArticleUseCase(articles, reports).execute(article.id)

    assert result.article.status == ArticleStatus.VERIFIED
    assert result.report is not None
    assert result.report.verdict == Verdict.FALSE
    assert result.report.claims[0].assessment == "unsupported"
    assert result.report.sources[0].url == "https://example.com"


@pytest.mark.asyncio
async def test_get_article_not_found_raises() -> None:
    articles = FakeArticleRepository()
    reports = FakeVerificationReportRepository()

    with pytest.raises(NotFoundError):
        await GetArticleUseCase(articles, reports).execute(uuid4())


@pytest.mark.asyncio
async def test_list_articles_only_returns_submitters_own_articles() -> None:
    articles = FakeArticleRepository()
    user_a = uuid4()
    user_b = uuid4()
    await articles.create(
        Article(submitted_by_id=user_a, source_type=SourceType.TEXT, raw_text="a1")
    )
    await articles.create(
        Article(submitted_by_id=user_a, source_type=SourceType.TEXT, raw_text="a2")
    )
    await articles.create(
        Article(submitted_by_id=user_b, source_type=SourceType.TEXT, raw_text="b1")
    )

    result = await ListArticlesUseCase(articles).execute(user_a)

    assert len(result) == 2
    assert all(a.submitted_by_id == user_a for a in result)
