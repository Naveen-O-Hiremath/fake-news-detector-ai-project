"""Application-layer DTOs for article submission and verification."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.domain.entities.verification_report import EvidenceSource, ExtractedClaim
from app.domain.enums import ArticleStatus, SourceType, Verdict


@dataclass(frozen=True)
class SubmitArticleInput:
    submitted_by_id: UUID
    source_type: SourceType
    raw_text: str
    source_url: str | None = None


@dataclass(frozen=True)
class ArticleOutput:
    id: UUID
    submitted_by_id: UUID
    source_type: SourceType
    source_url: str | None
    language: str | None
    status: ArticleStatus
    error_message: str | None
    created_at: datetime


@dataclass(frozen=True)
class VerificationReportOutput:
    verdict: Verdict
    confidence_score: float
    explanation: str
    claims: list[ExtractedClaim]
    sources: list[EvidenceSource]
    created_at: datetime


@dataclass(frozen=True)
class ArticleWithReportOutput:
    article: ArticleOutput
    report: VerificationReportOutput | None
