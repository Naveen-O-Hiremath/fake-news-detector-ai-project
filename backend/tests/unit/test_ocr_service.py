"""Tests the validation/error paths in ocr_service that don't require the
Tesseract or poppler system binaries (not installed on the host — only in
the Docker image). Real OCR extraction is exercised in the containerized
environment where those binaries are present."""

import pytest

from app.core.exceptions import ValidationAppError
from app.infrastructure.ai.ocr_service import extract_text_from_pdf, extract_text_from_upload


def test_extract_text_from_upload_rejects_unsupported_content_type() -> None:
    with pytest.raises(ValidationAppError, match="Unsupported file type"):
        extract_text_from_upload("application/zip", b"not a real file")


def test_extract_text_from_pdf_rejects_corrupt_bytes() -> None:
    with pytest.raises(ValidationAppError):
        extract_text_from_pdf(b"this is not a pdf")
