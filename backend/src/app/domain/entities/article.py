"""Article domain entity — a piece of content (text/URL/image/PDF) submitted
for fact-checking."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.domain.enums import ArticleStatus, SourceType


@dataclass
class Article:
    submitted_by_id: UUID
    source_type: SourceType
    raw_text: str
    id: UUID = field(default_factory=uuid4)
    source_url: str | None = None
    language: str | None = None
    status: ArticleStatus = ArticleStatus.PENDING
    error_message: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def mark_processing(self) -> None:
        self.status = ArticleStatus.PROCESSING

    def mark_verified(self) -> None:
        self.status = ArticleStatus.VERIFIED
        self.error_message = None

    def mark_failed(self, message: str) -> None:
        self.status = ArticleStatus.FAILED
        self.error_message = message
