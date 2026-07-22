"""Language detection for submitted content (ISO 639-1 codes)."""

from langdetect import LangDetectException, detect


def detect_language(text: str) -> str | None:
    try:
        return str(detect(text))
    except LangDetectException:
        return None
