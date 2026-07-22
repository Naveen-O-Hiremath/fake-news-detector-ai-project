"""Article submission and retrieval endpoints — the fake-news detection
pipeline's entry points. Submission creates the article row and enqueues the
async verification job; results are polled via GET once the job finishes."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, UploadFile, status

from app.api.deps import CurrentUser, get_article_repository, get_verification_report_repository
from app.api.schemas import (
    ArticleListResponse,
    ArticleResponse,
    ArticleSubmitTextRequest,
    ArticleSubmitUrlRequest,
    ArticleWithReportResponse,
    DailyVolumeResponse,
    DashboardStatsResponse,
    EvidenceSourceResponse,
    ExtractedClaimResponse,
    VerdictCountResponse,
    VerificationReportResponse,
)
from app.application.dto.article_dto import (
    ArticleOutput,
    ArticleWithReportOutput,
    SubmitArticleInput,
)
from app.application.use_cases.articles.get_article import GetArticleUseCase
from app.application.use_cases.articles.get_dashboard_stats import GetDashboardStatsUseCase
from app.application.use_cases.articles.list_articles import ListArticlesUseCase
from app.application.use_cases.articles.submit_article import SubmitArticleUseCase
from app.core.exceptions import PermissionDeniedError
from app.domain.enums import SourceType, UserRole
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository
from app.infrastructure.ai.ocr_service import extract_text_from_upload
from app.infrastructure.web.url_content_extractor import extract_text_from_url
from app.workers.verification_tasks import verify_article_task

router = APIRouter(prefix="/articles", tags=["articles"])


def _to_response(article: ArticleOutput) -> ArticleResponse:
    return ArticleResponse(
        id=article.id,
        source_type=article.source_type,
        source_url=article.source_url,
        language=article.language,
        status=article.status,
        error_message=article.error_message,
        created_at=article.created_at,
    )


def _to_report_response(result: ArticleWithReportOutput) -> ArticleWithReportResponse:
    report = result.report
    return ArticleWithReportResponse(
        article=_to_response(result.article),
        report=(
            VerificationReportResponse(
                verdict=report.verdict,
                confidence_score=report.confidence_score,
                explanation=report.explanation,
                claims=[
                    ExtractedClaimResponse(
                        text=c.text, assessment=c.assessment, reasoning=c.reasoning
                    )
                    for c in report.claims
                ],
                sources=[EvidenceSourceResponse(url=s.url, title=s.title) for s in report.sources],
                created_at=report.created_at,
            )
            if report
            else None
        ),
    )


async def _submit_and_enqueue(
    current_user: CurrentUser,
    article_repository: ArticleRepository,
    source_type: SourceType,
    raw_text: str,
    source_url: str | None,
) -> ArticleResponse:
    use_case = SubmitArticleUseCase(article_repository)
    result = await use_case.execute(
        SubmitArticleInput(
            submitted_by_id=current_user.id,
            source_type=source_type,
            raw_text=raw_text,
            source_url=source_url,
        )
    )
    verify_article_task.delay(str(result.id))
    return _to_response(result)


@router.post("/text", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def submit_text(
    payload: ArticleSubmitTextRequest,
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
) -> ArticleResponse:
    return await _submit_and_enqueue(
        current_user, article_repository, SourceType.TEXT, payload.text, None
    )


@router.post("/url", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def submit_url(
    payload: ArticleSubmitUrlRequest,
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
) -> ArticleResponse:
    url = str(payload.url)
    text = await extract_text_from_url(url)
    return await _submit_and_enqueue(current_user, article_repository, SourceType.URL, text, url)


@router.post("/upload", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
async def submit_upload(
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
    file: UploadFile,
) -> ArticleResponse:
    content_type = file.content_type or ""
    file_bytes = await file.read()
    text = extract_text_from_upload(content_type, file_bytes)
    source_type = SourceType.PDF if content_type == "application/pdf" else SourceType.IMAGE
    return await _submit_and_enqueue(current_user, article_repository, source_type, text, None)


@router.get("", response_model=ArticleListResponse)
async def list_articles(
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> ArticleListResponse:
    use_case = ListArticlesUseCase(article_repository)
    articles = await use_case.execute(current_user.id, offset=offset, limit=limit)
    return ArticleListResponse(items=[_to_response(a) for a in articles], total=len(articles))


@router.get("/stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
    report_repository: Annotated[
        VerificationReportRepository, Depends(get_verification_report_repository)
    ],
) -> DashboardStatsResponse:
    use_case = GetDashboardStatsUseCase(article_repository, report_repository)
    stats = await use_case.execute(current_user.id)
    return DashboardStatsResponse(
        total_articles=stats.total_articles,
        verified_count=stats.verified_count,
        flagged_count=stats.flagged_count,
        pending_count=stats.pending_count,
        verdict_distribution=[
            VerdictCountResponse(verdict=v.verdict, count=v.count)
            for v in stats.verdict_distribution
        ],
        daily_volume=[
            DailyVolumeResponse(date=d.date, verified=d.verified, flagged=d.flagged)
            for d in stats.daily_volume
        ],
    )


@router.get("/{article_id}", response_model=ArticleWithReportResponse)
async def get_article(
    article_id: UUID,
    current_user: CurrentUser,
    article_repository: Annotated[ArticleRepository, Depends(get_article_repository)],
    report_repository: Annotated[
        VerificationReportRepository, Depends(get_verification_report_repository)
    ],
) -> ArticleWithReportResponse:
    use_case = GetArticleUseCase(article_repository, report_repository)
    result = await use_case.execute(article_id)

    if result.article.submitted_by_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise PermissionDeniedError("You do not have access to this article")

    return _to_report_response(result)
