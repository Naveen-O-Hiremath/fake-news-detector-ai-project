"""Fetches a submitted URL and extracts its main readable text for
fact-checking, stripping navigation/script/style boilerplate."""

import httpx
from bs4 import BeautifulSoup

from app.core.exceptions import ValidationAppError

MAX_URL_TEXT_CHARS = 20000
_USER_AGENT = "Mozilla/5.0 (compatible; FakeNewsDetectorBot/1.0)"
_STRIPPED_TAGS = ["script", "style", "nav", "header", "footer", "aside", "noscript", "form"]


async def extract_text_from_url(url: str) -> str:
    try:
        async with httpx.AsyncClient(
            timeout=15.0, follow_redirects=True, headers={"User-Agent": _USER_AGENT}
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ValidationAppError(f"Could not fetch the URL: {exc}") from exc

    content_type = response.headers.get("content-type", "")
    if "html" not in content_type:
        raise ValidationAppError("The URL did not return an HTML page")

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(_STRIPPED_TAGS):
        tag.decompose()

    text = " ".join(soup.get_text(separator=" ").split())
    if not text:
        raise ValidationAppError("No readable text found at the URL")
    return text[:MAX_URL_TEXT_CHARS]
