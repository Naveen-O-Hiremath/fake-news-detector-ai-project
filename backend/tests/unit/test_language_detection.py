from app.infrastructure.ai.language_detection_service import detect_language


def test_detect_language_identifies_english() -> None:
    assert detect_language("The quick brown fox jumps over the lazy dog.") == "en"


def test_detect_language_identifies_spanish() -> None:
    assert detect_language("El rápido zorro marrón salta sobre el perro perezoso.") == "es"


def test_detect_language_returns_none_for_undetectable_input() -> None:
    assert detect_language("") is None
    assert detect_language("12345 !!! ???") is None
