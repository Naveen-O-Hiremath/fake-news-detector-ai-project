"""Tests the fact-check service's prompt/response handling in isolation —
`generate_content_with_search` is mocked so these never touch the network,
using response shapes captured from the real Gemini API during development."""

from unittest.mock import AsyncMock, patch

import pytest

from app.domain.enums import Verdict
from app.infrastructure.ai.fact_check_service import FactCheckError, run_fact_check


def _response(text: str, *, finish_reason: str = "STOP", grounding_chunks=None) -> dict:
    candidate = {
        "content": {"parts": [{"text": text}]},
        "finishReason": finish_reason,
    }
    if grounding_chunks is not None:
        candidate["groundingMetadata"] = {"groundingChunks": grounding_chunks}
    return {"candidates": [candidate]}


@pytest.mark.asyncio
async def test_run_fact_check_parses_claims_verdict_and_sources() -> None:
    response = _response(
        '{"claims": [{"text": "The sky is green", "assessment": "unsupported", '
        '"reasoning": "Scientific consensus says the sky is blue."}], '
        '"verdict": "false", "confidence_score": 0.95, '
        '"explanation": "This claim contradicts basic atmospheric science."}',
        grounding_chunks=[
            {"web": {"uri": "https://nasa.gov/sky", "title": "nasa.gov"}},
            {"web": {"uri": "https://wikipedia.org/sky", "title": "wikipedia.org"}},
        ],
    )

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ):
        result = await run_fact_check("The sky is green.", "en")

    assert result.verdict == Verdict.FALSE
    assert result.confidence_score == 0.95
    assert len(result.claims) == 1
    assert result.claims[0].assessment == "unsupported"
    assert len(result.sources) == 2
    assert result.sources[0].url == "https://nasa.gov/sky"


@pytest.mark.asyncio
async def test_run_fact_check_strips_markdown_fences() -> None:
    response = _response(
        '```json\n{"claims": [], "verdict": "unverifiable", "confidence_score": 0.2, '
        '"explanation": "No checkable claims found."}\n```'
    )

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ):
        result = await run_fact_check("just an opinion piece", None)

    assert result.verdict == Verdict.UNVERIFIABLE
    assert result.claims == []
    assert result.sources == []


@pytest.mark.asyncio
async def test_run_fact_check_clamps_out_of_range_confidence() -> None:
    response = _response(
        '{"claims": [], "verdict": "true", "confidence_score": 1.4, "explanation": "ok"}'
    )

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ):
        result = await run_fact_check("text", None)

    assert result.confidence_score == 1.0


@pytest.mark.asyncio
async def test_run_fact_check_raises_on_invalid_json() -> None:
    response = _response("not valid json at all")

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ), pytest.raises(FactCheckError):
        await run_fact_check("text", None)


@pytest.mark.asyncio
async def test_run_fact_check_raises_when_no_candidates() -> None:
    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value={"candidates": []}),
    ), pytest.raises(FactCheckError):
        await run_fact_check("text", None)


@pytest.mark.asyncio
async def test_run_fact_check_raises_when_stopped_early() -> None:
    response = _response("partial output", finish_reason="MAX_TOKENS")

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ), pytest.raises(FactCheckError):
        await run_fact_check("text", None)


@pytest.mark.asyncio
async def test_run_fact_check_deduplicates_repeated_source_urls() -> None:
    response = _response(
        '{"claims": [], "verdict": "true", "confidence_score": 0.5, "explanation": "ok"}',
        grounding_chunks=[
            {"web": {"uri": "https://reuters.com/a", "title": "reuters.com"}},
            {"web": {"uri": "https://reuters.com/a", "title": "reuters.com"}},
        ],
    )

    with patch(
        "app.infrastructure.ai.fact_check_service.generate_content_with_search",
        new=AsyncMock(return_value=response),
    ):
        result = await run_fact_check("text", None)

    assert len(result.sources) == 1


def test_truncates_long_input_and_notes_it() -> None:
    from app.infrastructure.ai.fact_check_service import MAX_INPUT_CHARS, _build_prompt

    long_text = "x" * (MAX_INPUT_CHARS + 500)
    prompt = _build_prompt(long_text, None)

    assert "truncated" in prompt
    assert len(prompt) < len(long_text) + 2000
