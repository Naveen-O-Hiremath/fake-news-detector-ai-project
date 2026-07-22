"""Celery tasks driving the fact-checking pipeline: given an article ID,
detect its language, run the Gemini-backed fact-check (claim extraction +
web-search-grounded verdict), and persist the resulting verification
report.

Celery tasks are synchronous; the app's DB/AI layers are async throughout,
so each task wraps a single `asyncio.run()` call around one self-contained
async unit of work. Deliberately does NOT reuse the FastAPI app's
module-level `engine`/`AsyncSessionLocal` (infrastructure.database.session)
— that engine's connection pool is fine for uvicorn's single long-lived
event loop, but `asyncio.run()` gives each task invocation a *new* event
loop, and asyncpg connections are bound to the loop that created them.
Reusing the shared pool across task invocations intermittently crashes with
a low-level "connection from a different event loop" error. Each call here
creates its own short-lived, unpooled engine and disposes it afterward.
"""

import asyncio
from uuid import UUID

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.core.logging import get_logger
from app.domain.entities.verification_report import VerificationReport
from app.infrastructure.ai.fact_check_service import run_fact_check
from app.infrastructure.ai.language_detection_service import detect_language
from app.infrastructure.messaging.celery_app import celery_app
from app.infrastructure.repositories.sqlalchemy_article_repository import (
    SqlAlchemyArticleRepository,
)
from app.infrastructure.repositories.sqlalchemy_verification_report_repository import (
    SqlAlchemyVerificationReportRepository,
)

logger = get_logger(__name__)


async def _verify_article(  # pragma: no cover — DB-dependent, see test_verify_article_task_postgres
    article_id: UUID, *, database_url: str | None = None
) -> None:
    engine = create_async_engine(database_url or get_settings().database_url, poolclass=NullPool)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    try:
        async with session_factory() as session:
            articles = SqlAlchemyArticleRepository(session)
            reports = SqlAlchemyVerificationReportRepository(session)

            article = await articles.get_by_id(article_id)
            if article is None:
                logger.warning("verify_article.article_not_found", article_id=str(article_id))
                return

            article.mark_processing()
            await articles.update(article)
            await session.commit()

            try:
                article.language = detect_language(article.raw_text)
                result = await run_fact_check(article.raw_text, article.language)

                report = VerificationReport(
                    article_id=article.id,
                    verdict=result.verdict,
                    confidence_score=result.confidence_score,
                    explanation=result.explanation,
                    claims=result.claims,
                    sources=result.sources,
                )
                await reports.create(report)

                article.mark_verified()
                await articles.update(article)
                await session.commit()
            except Exception as exc:
                logger.error("verify_article.failed", article_id=str(article_id), error=str(exc))
                await session.rollback()
                article.mark_failed(str(exc)[:500])
                await articles.update(article)
                await session.commit()
    finally:
        await engine.dispose()


@celery_app.task(name="verification.verify_article")  # type: ignore[untyped-decorator]
def verify_article_task(article_id: str) -> None:
    asyncio.run(_verify_article(UUID(article_id)))


@celery_app.task(name="verification.ping")  # type: ignore[untyped-decorator]
def ping() -> str:
    return "pong"
