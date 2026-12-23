
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError

from api.core.config import settings


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def verify_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require": ["sub", "type", "iat", "exp"],
            },
        )

        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")

        user_id = int(payload["sub"])

        if user_id <= 0:
            raise InvalidTokenError("Invalid user ID")

        return user_id

    except (InvalidTokenError, ValueError, TypeError) as exc:
        raise InvalidTokenError("Invalid or expired access token") from exc
