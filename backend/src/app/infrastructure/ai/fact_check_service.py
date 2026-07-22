"""Orchestrates the fact-checking LLM call: builds the prompt, invokes
Gemini with web-search grounding, and turns the JSON response into domain
objects (extracted claims, an overall verdict, confidence, explanation, and
the real citation URLs the model actually retrieved).

Structured output (`responseSchema`) and tool use (`google_search`) are
mutually exclusive on the Gemini API (verified directly against the live
API — a 400 `Tool use with a response mime type: 'application/json' is
unsupported`), so the JSON shape is prompt-enforced here and parsed
defensively rather than schema-enforced by the API.
"""

import json
import re
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

from app.core.exceptions import AppError
from app.domain.entities.verification_report import EvidenceSource, ExtractedClaim
from app.domain.enums import Verdict
from app.infrastructure.ai.gemini_client import generate_content_with_search
from app.infrastructure.ai.trusted_sources import TRUSTED_NEWS_AND_FACT_CHECK_DOMAINS

MAX_INPUT_CHARS = 6000


class FactCheckError(AppError):
    status_code = 502
    error_code = "fact_check_failed"


class _ClaimPayload(BaseModel):
    text: str
    assessment: Literal["supported", "unsupported", "misleading", "unverifiable"]
    reasoning: str


class _FactCheckPayload(BaseModel):
    claims: list[_ClaimPayload] = Field(default_factory=list)
    verdict: Literal["true", "mostly_true", "mixed", "mostly_false", "false", "unverifiable"]
    confidence_score: float
    explanation: str


@dataclass(frozen=True)
class FactCheckResult:
    claims: list[ExtractedClaim]
    verdict: Verdict
    confidence_score: float
    explanation: str
    sources: list[EvidenceSource]


def _build_prompt(text: str, language: str | None) -> str:
    truncated = text[:MAX_INPUT_CHARS]
    truncation_note = (
        f"\n\n[Note: content was truncated to the first {MAX_INPUT_CHARS} characters.]"
        if len(text) > MAX_INPUT_CHARS
        else ""
    )
    trusted = ", ".join(TRUSTED_NEWS_AND_FACT_CHECK_DOMAINS[:10])
    language_note = f", in {language}" if language else ""

    instructions = [
        "You are a rigorous, impartial fact-checking analyst. Analyze the SUBMITTED "
        "CONTENT below.",
        "",
        "1. Extract the distinct, checkable factual claims made in the content "
        "(ignore pure opinion or rhetoric). If there are no checkable factual "
        "claims, return an empty claims list.",
        '2. For each claim, use web search to find current evidence and assess it '
        'as one of: "supported", "unsupported", "misleading", "unverifiable". '
        "Give one or two sentences of reasoning citing what you found.",
        "3. Weigh evidence from established wire services, fact-checking "
        f"organizations, and recognized institutions (e.g. {trusted}, and "
        "similar) more heavily than unverified sources.",
        '4. Give an overall verdict for the content as a whole: "true", '
        '"mostly_true", "mixed", "mostly_false", "false", or "unverifiable". '
        'Only use "unverifiable" when there is genuinely insufficient evidence '
        "either way — not as a default when you're merely unsure.",
        "5. Give a confidence_score between 0.0 and 1.0 reflecting how certain "
        "you are in the verdict given the evidence you found.",
        f"6. Write a clear explanation a general reader can follow{language_note}.",
        "",
        "Respond with ONLY a single raw JSON object — no markdown code fences, "
        "no text before or after — matching exactly this shape:",
        '{"claims": [{"text": string, "assessment": '
        '"supported"|"unsupported"|"misleading"|"unverifiable", "reasoning": '
        'string}], "verdict": '
        '"true"|"mostly_true"|"mixed"|"mostly_false"|"false"|"unverifiable", '
        '"confidence_score": number, "explanation": string}',
        "",
        "SUBMITTED CONTENT:",
        '"""',
        f'{truncated}\n"""{truncation_note}',
    ]
    return "\n".join(instructions)


def _strip_markdown_fence(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    return stripped.strip()


def _extract_text(response_json: dict[str, Any]) -> str:
    candidates = response_json.get("candidates") or []
    if not candidates:
        raise FactCheckError("Gemini returned no candidates — the request may have been blocked")

    candidate = candidates[0]
    finish_reason = candidate.get("finishReason")
    if finish_reason not in ("STOP", None):
        raise FactCheckError(f"Gemini stopped early: {finish_reason}")

    parts = candidate.get("content", {}).get("parts", [])
    text_parts = [p["text"] for p in parts if "text" in p]
    if not text_parts:
        raise FactCheckError("Gemini response contained no text output")
    return "".join(text_parts)


def _extract_sources(response_json: dict[str, Any]) -> list[EvidenceSource]:
    candidates = response_json.get("candidates") or []
    if not candidates:
        return []
    grounding = candidates[0].get("groundingMetadata", {})
    chunks = grounding.get("groundingChunks", [])

    sources: list[EvidenceSource] = []
    seen_urls: set[str] = set()
    for chunk in chunks:
        web = chunk.get("web")
        if not web:
            continue
        url = web.get("uri")
        title = web.get("title")
        if url and url not in seen_urls:
            seen_urls.add(url)
            sources.append(EvidenceSource(url=url, title=title or url))
    return sources


async def run_fact_check(text: str, language: str | None) -> FactCheckResult:
    prompt = _build_prompt(text, language)
    response_json = await generate_content_with_search(prompt)

    raw_text = _strip_markdown_fence(_extract_text(response_json))
    try:
        parsed = json.loads(raw_text)
        payload = _FactCheckPayload.model_validate(parsed)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise FactCheckError(f"Could not parse Gemini's response as valid JSON: {exc}") from exc

    return FactCheckResult(
        claims=[
            ExtractedClaim(text=c.text, assessment=c.assessment, reasoning=c.reasoning)
            for c in payload.claims
        ],
        verdict=Verdict(payload.verdict),
        confidence_score=max(0.0, min(1.0, payload.confidence_score)),
        explanation=payload.explanation,
        sources=_extract_sources(response_json),
    )
