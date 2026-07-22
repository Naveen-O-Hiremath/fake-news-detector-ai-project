"""Concrete `VerificationReportRepository` backed by SQLAlchemy 2 async
sessions."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.verification_report import (
    EvidenceSource,
    ExtractedClaim,
    VerificationReport,
)
from app.domain.repositories.verification_report_repository import VerificationReportRepository
from app.infrastructure.database.models.verification_report_model import VerificationReportModel


def _to_entity(model: VerificationReportModel) -> VerificationReport:
    return VerificationReport(
        id=model.id,
        article_id=model.article_id,
        verdict=model.verdict,
        confidence_score=model.confidence_score,
        explanation=model.explanation,
        claims=[ExtractedClaim(**c) for c in model.claims],
        sources=[EvidenceSource(**s) for s in model.sources],
        created_at=model.created_at,
    )


class SqlAlchemyVerificationReportRepository(VerificationReportRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, report: VerificationReport) -> VerificationReport:
        model = VerificationReportModel(
            id=report.id,
            article_id=report.article_id,
            verdict=report.verdict,
            confidence_score=report.confidence_score,
            explanation=report.explanation,
            claims=[
                {"text": c.text, "assessment": c.assessment, "reasoning": c.reasoning}
                for c in report.claims
            ],
            sources=[{"url": s.url, "title": s.title} for s in report.sources],
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return _to_entity(model)

    async def get_by_article_id(self, article_id: UUID) -> VerificationReport | None:
        result = await self._session.execute(
            select(VerificationReportModel).where(VerificationReportModel.article_id == article_id)
        )
        model = result.scalar_one_or_none()
        return _to_entity(model) if model else None
