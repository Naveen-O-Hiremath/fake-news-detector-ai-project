"""Application-layer DTOs for dashboard analytics and the verifications list."""

from dataclasses import dataclass

from app.application.dto.article_dto import ArticleOutput, VerificationReportOutput
from app.domain.enums import Verdict


@dataclass(frozen=True)
class VerdictCount:
    verdict: Verdict
    count: int


@dataclass(frozen=True)
class DailyVolumePoint:
    date: str
    verified: int
    flagged: int


@dataclass(frozen=True)
class DashboardStatsOutput:
    total_articles: int
    verified_count: int
    flagged_count: int
    pending_count: int
    verdict_distribution: list[VerdictCount]
    daily_volume: list[DailyVolumePoint]


@dataclass(frozen=True)
class VerificationRecordOutput:
    article: ArticleOutput
    report: VerificationReportOutput
