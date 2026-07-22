"""Thin client for the Gemini API (`generateContent`).

Talks to the REST endpoint directly via httpx rather than the `google-genai`
SDK: the request/response shapes here were verified against the live API
during development (`generateContent`, `tools: [{"google_search": {}}]`,
`groundingMetadata.groundingChunks[].web.{uri,title}`), which is a stronger
guarantee than trusting SDK documentation for a fast-moving API surface.
"""

from typing import Any

import httpx

from app.core.config import get_settings
from app.core.exceptions import AppError

_API_BASE = "https://generativelanguage.googleapis.com/v1beta"


class GeminiApiError(AppError):
    status_code = 502
    error_code = "gemini_api_error"


async def generate_content_with_search(prompt: str) -> dict[str, Any]:
    """Calls `models.generateContent` with the `google_search` grounding
    tool enabled and a plain-text (non-schema) response — structured output
    (`responseSchema`) and tool use are mutually exclusive on this API, so
    callers that need structured data must prompt for JSON explicitly and
    parse the response text themselves.
    """
    settings = get_settings()
    if not settings.gemini_api_key:
        raise GeminiApiError(
            "GEMINI_API_KEY is not set — add it to backend/.env to enable "
            "AI-powered fact-checking."
        )

    url = f"{_API_BASE}/models/{settings.gemini_model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
    }

    headers = {"x-goog-api-key": settings.gemini_api_key}
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, headers=headers, json=payload)

    if response.status_code != 200:
        raise GeminiApiError(f"Gemini API returned {response.status_code}: {response.text[:500]}")

    result: dict[str, Any] = response.json()
    return result
