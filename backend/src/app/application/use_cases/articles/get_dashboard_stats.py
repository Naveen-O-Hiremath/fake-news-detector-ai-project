"""Use case: aggregate a user's article/verification history into dashboard
stats — status counts, verdict distribution, and a daily volume timeline."""

from collections import defaultdict
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.application.dto.dashboard_dto import DailyVolumePoint, DashboardStatsOutput, VerdictCount
from app.domain.entities.verification_report import VerificationReport
from app.domain.enums import ArticleStatus, Verdict
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository

_GOOD_VERDICTS = {Verdict.TRUE, Verdict.MOSTLY_TRUE}
_BAD_VERDICTS = {Verdict.MOSTLY_FALSE, Verdict.FALSE}
_MAX_ARTICLES_SCANNED = 2000


class GetDashboardStatsUseCase:
    def __init__(
        self,
        article_repository: ArticleRepository,
        report_repository: VerificationReportRepository,
    ) -> None:
        self._articles = article_repository
        self._reports = report_repository

    async def execute(self, submitter_id: UUID, *, volume_days: int = 14) -> DashboardStatsOutput:
        articles = await self._articles.list_by_submitter(
            submitter_id, offset=0, limit=_MAX_ARTICLES_SCANNED
        )
        pending_count = sum(
            1 for a in articles if a.status in (ArticleStatus.PENDING, ArticleStatus.PROCESSING)
        )
        verified_articles = [a for a in articles if a.status == ArticleStatus.VERIFIED]

        reports: list[VerificationReport] = []
        for article in verified_articles:
            report = await self._reports.get_by_article_id(article.id)
            if report is not None:
                reports.append(report)

        verdict_counts: dict[Verdict, int] = dict.fromkeys(Verdict, 0)
        for report in reports:
            verdict_counts[report.verdict] += 1

        verified_count = sum(verdict_counts[v] for v in _GOOD_VERDICTS)
        flagged_count = sum(verdict_counts[v] for v in _BAD_VERDICTS)

        daily_volume = _build_daily_volume(reports, volume_days)

        return DashboardStatsOutput(
            total_articles=len(articles),
            verified_count=verified_count,
            flagged_count=flagged_count,
            pending_count=pending_count,
            verdict_distribution=[
                VerdictCount(verdict=v, count=verdict_counts[v]) for v in Verdict
            ],
            daily_volume=daily_volume,
        )


def _build_daily_volume(reports: list[VerificationReport], days: int) -> list[DailyVolumePoint]:
    since = (datetime.now(UTC) - timedelta(days=days - 1)).date()
    buckets: dict[str, dict[str, int]] = defaultdict(lambda: {"verified": 0, "flagged": 0})
    for i in range(days):
        buckets[(since + timedelta(days=i)).isoformat()]

    for report in reports:
        day = report.created_at.date()
        if day < since:
            continue
        key = day.isoformat()
        if report.verdict in _GOOD_VERDICTS:
            buckets[key]["verified"] += 1
        elif report.verdict in _BAD_VERDICTS:
            buckets[key]["flagged"] += 1

    return [
        DailyVolumePoint(date=day, verified=counts["verified"], flagged=counts["flagged"])
        for day, counts in sorted(buckets.items())
    ]
