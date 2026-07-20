from uuid import uuid4

import pytest

from app.core.exceptions import TokenError
from app.infrastructure.security.jwt_handler import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
)


def test_access_token_round_trips() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)
    assert decode_token(token, expected_type=TokenType.ACCESS) == user_id


def test_refresh_token_round_trips() -> None:
    user_id = uuid4()
    token = create_refresh_token(user_id)
    assert decode_token(token, expected_type=TokenType.REFRESH) == user_id


def test_wrong_token_type_rejected() -> None:
    token = create_access_token(uuid4())
    with pytest.raises(TokenError):
        decode_token(token, expected_type=TokenType.REFRESH)


def test_garbage_token_rejected() -> None:
    with pytest.raises(TokenError):
        decode_token("not-a-real-token", expected_type=TokenType.ACCESS)
