"""Repository port for `VerificationReport` — implemented in the
infrastructure layer."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.verification_report import VerificationReport


class VerificationReportRepository(ABC):
    @abstractmethod
    async def create(self, report: VerificationReport) -> VerificationReport: ...

    @abstractmethod
    async def get_by_article_id(self, article_id: UUID) -> VerificationReport | None: ...
