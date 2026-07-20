"""Password hashing utilities (Argon2 via passlib).

JWT issuance/verification lives in `infrastructure.security.jwt_handler` —
this module is deliberately framework/storage agnostic.
"""

from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    return str(_pwd_context.hash(plain_password))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bool(_pwd_context.verify(plain_password, hashed_password))
