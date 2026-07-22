"""Use case: list a user's completed verification records (article +
report), most recently verified first."""

from uuid import UUID

from app.application.dto.article_dto import ArticleOutput, VerificationReportOutput
from app.application.dto.dashboard_dto import VerificationRecordOutput
from app.domain.enums import ArticleStatus
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository

_MAX_ARTICLES_SCANNED = 2000


class ListVerificationsUseCase:
    def __init__(
        self,
        article_repository: ArticleRepository,
        report_repository: VerificationReportRepository,
    ) -> None:
        self._articles = article_repository
        self._reports = report_repository

    async def execute(
        self, submitter_id: UUID, *, offset: int = 0, limit: int = 50
    ) -> list[VerificationRecordOutput]:
        articles = await self._articles.list_by_submitter(
            submitter_id, offset=0, limit=_MAX_ARTICLES_SCANNED
        )
        verified_articles = [a for a in articles if a.status == ArticleStatus.VERIFIED]

        records: list[VerificationRecordOutput] = []
        for article in verified_articles:
            report = await self._reports.get_by_article_id(article.id)
            if report is None:
                continue
            records.append(
                VerificationRecordOutput(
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
                    report=VerificationReportOutput(
                        verdict=report.verdict,
                        confidence_score=report.confidence_score,
                        explanation=report.explanation,
                        claims=report.claims,
                        sources=report.sources,
                        created_at=report.created_at,
                    ),
                )
            )

        records.sort(key=lambda r: r.report.created_at, reverse=True)
        return records[offset : offset + limit]
