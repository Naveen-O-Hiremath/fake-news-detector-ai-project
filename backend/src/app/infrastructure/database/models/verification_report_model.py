"""SQLAlchemy ORM mapping for verification reports — the AI-generated
verdict for an article. `claims` and `sources` are stored as JSONB since
they're structured-but-variable AI output, not relationally queried yet."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.enums import Verdict
from app.infrastructure.database.base import Base, UUIDPrimaryKeyMixin
from app.infrastructure.database.models.article_model import ArticleModel  # noqa: F401


class VerificationReportModel(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "verification_reports"

    article_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    verdict: Mapped[Verdict] = mapped_column(
        Enum(
            Verdict,
            name="verdict",
            native_enum=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
    )
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    claims: Mapped[list[dict[str, str]]] = mapped_column(JSONB, default=list, nullable=False)
    sources: Mapped[list[dict[str, str]]] = mapped_column(JSONB, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
