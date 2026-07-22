"""Text extraction from uploaded attachments — images via Tesseract OCR,
PDFs via direct text extraction with an OCR fallback for scanned pages.

The Tesseract/poppler-dependent paths (`extract_text_from_image` and the PDF
OCR fallback) require system binaries only present in the Docker image, not
the host test environment — marked `pragma: no cover` and left to manual/
containerized verification. The validation and pypdf text-layer paths don't
need those binaries and are covered by tests/unit/test_ocr_service.py.
"""

import io

import pypdf
import pytesseract
from PIL import Image

from app.core.exceptions import ValidationAppError

SUPPORTED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}
SUPPORTED_PDF_TYPE = "application/pdf"


def extract_text_from_image(file_bytes: bytes) -> str:  # pragma: no cover
    try:
        image = Image.open(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValidationAppError("Could not read the uploaded image") from exc

    text: str = pytesseract.image_to_string(image)
    stripped = text.strip()
    if not stripped:
        raise ValidationAppError("No readable text found in the uploaded image")
    return stripped


def _ocr_scanned_pdf(file_bytes: bytes) -> str:  # pragma: no cover
    try:
        from pdf2image import convert_from_bytes

        images = convert_from_bytes(file_bytes)
    except Exception as exc:
        raise ValidationAppError(
            "This PDF has no extractable text and could not be OCR'd"
        ) from exc

    ocr_text = "\n\n".join(pytesseract.image_to_string(img).strip() for img in images)
    stripped = ocr_text.strip()
    if not stripped:
        raise ValidationAppError("No readable text found in the uploaded PDF")
    return stripped


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValidationAppError("Could not read the uploaded PDF") from exc

    pages_text = [page.extract_text() or "" for page in reader.pages]
    combined = "\n\n".join(p.strip() for p in pages_text if p.strip())

    if combined:
        return combined

    # No embedded text layer (likely a scanned PDF) — OCR each page image.
    return _ocr_scanned_pdf(file_bytes)


def extract_text_from_upload(content_type: str, file_bytes: bytes) -> str:
    if content_type in SUPPORTED_IMAGE_TYPES:
        return extract_text_from_image(file_bytes)
    if content_type == SUPPORTED_PDF_TYPE:
        return extract_text_from_pdf(file_bytes)
    raise ValidationAppError(
        f"Unsupported file type '{content_type}'. Upload a PNG, JPEG, WebP image, or a PDF."
    )
