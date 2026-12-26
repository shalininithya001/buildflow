from datetime import UTC, datetime, timedelta

import jwt
import pytest
from jwt.exceptions import InvalidTokenError

from buildflow.core.config import settings
from buildflow.core.jwt import create_access_token, verify_access_token


def test_create_and_verify_access_token():
    token = create_access_token(user_id=123)

    assert isinstance(token, str)
    assert verify_access_token(token) == 123


def test_verify_access_token_rejects_invalid_token():
    with pytest.raises(InvalidTokenError):
        verify_access_token("invalid-token")


def test_verify_access_token_rejects_refresh_token_type():
    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": "123",
            "type": "refresh",
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(InvalidTokenError):
        verify_access_token(token)


def test_verify_access_token_rejects_non_positive_user_id():
    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": "0",
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(InvalidTokenError):
        verify_access_token(token)
