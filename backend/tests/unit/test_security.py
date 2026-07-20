from app.core.security import hash_password, verify_password


def test_hash_password_is_not_plaintext() -> None:
    assert hash_password("my-password") != "my-password"


def test_verify_password_success() -> None:
    hashed = hash_password("correct-horse-battery-staple")
    assert verify_password("correct-horse-battery-staple", hashed) is True


def test_verify_password_failure() -> None:
    hashed = hash_password("correct-horse-battery-staple")
    assert verify_password("wrong-password", hashed) is False
