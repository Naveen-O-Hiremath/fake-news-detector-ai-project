"""Tests gemini_client's own logic (missing-key guard, HTTP error mapping)
with httpx mocked — no real network call."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.infrastructure.ai.gemini_client import GeminiApiError, generate_content_with_search


@pytest.mark.asyncio
async def test_raises_when_api_key_missing() -> None:
    with patch("app.infrastructure.ai.gemini_client.get_settings") as mock_settings:
        mock_settings.return_value.gemini_api_key = None
        with pytest.raises(GeminiApiError, match="GEMINI_API_KEY"):
            await generate_content_with_search("prompt")


@pytest.mark.asyncio
async def test_returns_parsed_json_on_success() -> None:
    mock_response = MagicMock(status_code=200)
    mock_response.json.return_value = {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}

    with patch("app.infrastructure.ai.gemini_client.get_settings") as mock_settings:
        mock_settings.return_value.gemini_api_key = "fake-key"
        mock_settings.return_value.gemini_model = "gemini-2.5-flash"
        with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_response)):
            result = await generate_content_with_search("prompt")

    assert result["candidates"][0]["content"]["parts"][0]["text"] == "ok"


@pytest.mark.asyncio
async def test_raises_on_non_200_response() -> None:
    mock_response = MagicMock(status_code=429, text="rate limited")

    with patch("app.infrastructure.ai.gemini_client.get_settings") as mock_settings:
        mock_settings.return_value.gemini_api_key = "fake-key"
        mock_settings.return_value.gemini_model = "gemini-2.5-flash"
        with (
            patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_response)),
            pytest.raises(GeminiApiError, match="429"),
        ):
            await generate_content_with_search("prompt")
