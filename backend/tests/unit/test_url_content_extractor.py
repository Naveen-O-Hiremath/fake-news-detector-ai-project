"""Tests URL fetch + HTML text extraction with httpx mocked — no real
network call."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.core.exceptions import ValidationAppError
from app.infrastructure.web.url_content_extractor import extract_text_from_url


def _mock_response(*, text: str, content_type: str = "text/html", status_code: int = 200):
    response = MagicMock(status_code=status_code, text=text)
    response.headers = {"content-type": content_type}
    response.raise_for_status = MagicMock()
    return response


@pytest.mark.asyncio
async def test_extracts_clean_text_and_strips_boilerplate() -> None:
    html = """
    <html><body>
      <nav>Site nav</nav>
      <script>console.log('x')</script>
      <style>.a{color:red}</style>
      <article><p>Real article content here.</p></article>
      <footer>Copyright footer</footer>
    </body></html>
    """
    response = _mock_response(text=html)

    with patch("httpx.AsyncClient.get", new=AsyncMock(return_value=response)):
        text = await extract_text_from_url("https://example.com/article")

    assert "Real article content here." in text
    assert "Site nav" not in text
    assert "Copyright footer" not in text
    assert "console.log" not in text


@pytest.mark.asyncio
async def test_rejects_non_html_content_type() -> None:
    response = _mock_response(text="binary data", content_type="application/pdf")

    with (
        patch("httpx.AsyncClient.get", new=AsyncMock(return_value=response)),
        pytest.raises(ValidationAppError, match="HTML page"),
    ):
        await extract_text_from_url("https://example.com/file.pdf")


@pytest.mark.asyncio
async def test_rejects_page_with_no_readable_text() -> None:
    response = _mock_response(text="<html><body><script>1</script></body></html>")

    with (
        patch("httpx.AsyncClient.get", new=AsyncMock(return_value=response)),
        pytest.raises(ValidationAppError, match="No readable text"),
    ):
        await extract_text_from_url("https://example.com/empty")


@pytest.mark.asyncio
async def test_wraps_http_errors() -> None:
    with patch(
        "httpx.AsyncClient.get",
        new=AsyncMock(side_effect=httpx.ConnectError("connection refused")),
    ), pytest.raises(ValidationAppError, match="Could not fetch"):
        await extract_text_from_url("https://unreachable.example.com")
