"""create articles and verification_reports tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-21
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

source_type_enum = postgresql.ENUM(
    "url", "image", "pdf", "text", name="source_type", create_type=False
)
article_status_enum = postgresql.ENUM(
    "pending", "processing", "verified", "failed", name="article_status", create_type=False
)
verdict_enum = postgresql.ENUM(
    "true", "mostly_true", "mixed", "mostly_false", "false", "unverifiable",
    name="verdict", create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    source_type_enum.create(bind, checkfirst=True)
    article_status_enum.create(bind, checkfirst=True)
    verdict_enum.create(bind, checkfirst=True)

    op.create_table(
        "articles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "submitted_by_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("source_type", source_type_enum, nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=8), nullable=True),
        sa.Column("status", article_status_enum, nullable=False, server_default="pending"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_articles_submitted_by_id", "articles", ["submitted_by_id"])

    op.create_table(
        "verification_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "article_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("articles.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("verdict", verdict_enum, nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("claims", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("sources", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_verification_reports_article_id", "verification_reports", ["article_id"], unique=True
    )


def downgrade() -> None:
    op.drop_index("ix_verification_reports_article_id", table_name="verification_reports")
    op.drop_table("verification_reports")
    op.drop_index("ix_articles_submitted_by_id", table_name="articles")
    op.drop_table("articles")

    bind = op.get_bind()
    verdict_enum.drop(bind, checkfirst=True)
    article_status_enum.drop(bind, checkfirst=True)
    source_type_enum.drop(bind, checkfirst=True)
