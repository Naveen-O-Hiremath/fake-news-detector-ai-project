"""Use case: fetch an article together with its verification report (if the
AI pipeline has finished)."""

from uuid import UUID

from app.application.dto.article_dto import (
    ArticleOutput,
    ArticleWithReportOutput,
    VerificationReportOutput,
)
from app.core.exceptions import NotFoundError
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository


class GetArticleUseCase:
    def __init__(
        self,
        article_repository: ArticleRepository,
        report_repository: VerificationReportRepository,
    ) -> None:
        self._articles = article_repository
        self._reports = report_repository

    async def execute(self, article_id: UUID) -> ArticleWithReportOutput:
        article = await self._articles.get_by_id(article_id)
        if article is None:
            raise NotFoundError(f"Article {article_id} not found")

        report = await self._reports.get_by_article_id(article_id)

        return ArticleWithReportOutput(
            article=ArticleOutput(
                id=article.id,
                submitted_by_id=article.submitted_by_id,
                source_type=article.source_type,
                source_url=article.source_url,
                language=article.language,
                status=article.status,
                error_message=article.error_message,
                created_at=article.created_at,
            ),
            report=(
                VerificationReportOutput(
                    verdict=report.verdict,
                    confidence_score=report.confidence_score,
                    explanation=report.explanation,
                    claims=report.claims,
                    sources=report.sources,
                    created_at=report.created_at,
                )
                if report
                else None
            ),
        )
