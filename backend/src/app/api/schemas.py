"""Pydantic v2 request/response schemas for the API boundary (v1).

Kept distinct from `application.dto` so the wire format can evolve
independently of internal use-case contracts.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl

from app.domain.enums import ArticleStatus, SourceType, UserRole, Verdict


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int


class HealthResponse(BaseModel):
    status: str
    dependencies: dict[str, str] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    error_code: str
    message: str


class ArticleSubmitTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


class ArticleSubmitUrlRequest(BaseModel):
    url: HttpUrl


class ArticleResponse(BaseModel):
    id: UUID
    source_type: SourceType
    source_url: str | None
    language: str | None
    status: ArticleStatus
    error_message: str | None
    created_at: datetime


class ArticleListResponse(BaseModel):
    items: list[ArticleResponse]
    total: int


class ExtractedClaimResponse(BaseModel):
    text: str
    assessment: str
    reasoning: str


class EvidenceSourceResponse(BaseModel):
    url: str
    title: str


class VerificationReportResponse(BaseModel):
    verdict: Verdict
    confidence_score: float
    explanation: str
    claims: list[ExtractedClaimResponse]
    sources: list[EvidenceSourceResponse]
    created_at: datetime


class ArticleWithReportResponse(BaseModel):
    article: ArticleResponse
    report: VerificationReportResponse | None


class VerdictCountResponse(BaseModel):
    verdict: Verdict
    count: int


class DailyVolumeResponse(BaseModel):
    date: str
    verified: int
    flagged: int


class DashboardStatsResponse(BaseModel):
    total_articles: int
    verified_count: int
    flagged_count: int
    pending_count: int
    verdict_distribution: list[VerdictCountResponse]
    daily_volume: list[DailyVolumeResponse]


class VerificationRecordResponse(BaseModel):
    article: ArticleResponse
    report: VerificationReportResponse


class VerificationListResponse(BaseModel):
    items: list[VerificationRecordResponse]
    total: int
