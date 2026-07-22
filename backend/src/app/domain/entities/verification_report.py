"""VerificationReport domain entity — the AI-generated verdict for an
article: extracted claims, an overall verdict, confidence, an explanation,
and the evidence sources consulted."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.domain.enums import Verdict


@dataclass(frozen=True)
class ExtractedClaim:
    text: str
    assessment: str
    reasoning: str


@dataclass(frozen=True)
class EvidenceSource:
    url: str
    title: str


@dataclass
class VerificationReport:
    article_id: UUID
    verdict: Verdict
    confidence_score: float
    explanation: str
    id: UUID = field(default_factory=uuid4)
    claims: list[ExtractedClaim] = field(default_factory=list)
    sources: list[EvidenceSource] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
