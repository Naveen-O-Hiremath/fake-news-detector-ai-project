"""Read-only endpoint over completed verification records (article +
report), most recently verified first — the "Verifications" view."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import CurrentUser, get_article_repository, get_verification_report_repository
from app.api.schemas import (
    ArticleResponse,
    EvidenceSourceResponse,
    ExtractedClaimResponse,
    VerificationListResponse,
    VerificationRecordResponse,
    VerificationReportResponse,
)
from app.application.dto.dashboard_dto import VerificationRecordOutput
from app.application.use_cases.articles.list_verifications import ListVerificationsUseCase
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository

router = APIRouter(prefix="/verifications", tags=["verifications"])


def _to_response(record: VerificationRecordOutput) -> VerificationRecordResponse:
    article = record.article
    report = record.report
    return VerificationRecordResponse(
        article=ArticleResponse(
            id=article.id,
            source_type=article.source_type,
            source_url=article.source_url,
            language=article.language,
            status=article.status,
            error_message=article.error_message,
            created_at=article.created_at,
        ),
        report=VerificationReportResponse(
            verdict=report.verdict,
            confidence_score=report.confidence_score,
            explanation=report.explanation,
            claims=[
                ExtractedClaimResponse(text=c.text, assessment=c.assessment, reasoning=c.reasoning)
                for c in report.claims
            ],
            sources=[EvidenceSourceResponse(url=s.url, title=s.title) for s in report.sources],
            created_at=report.created_at,
        ),
    )


@router.get("", response_model=VerificationListResponse)
async def list_verifications(
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
    report_repository: Annotated[
        VerificationReportRepository, Depends(get_verification_report_repository)
    ],
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> VerificationListResponse:
    use_case = ListVerificationsUseCase(article_repository, report_repository)
    records = await use_case.execute(current_user.id, offset=offset, limit=limit)
    return VerificationListResponse(items=[_to_response(r) for r in records], total=len(records))
