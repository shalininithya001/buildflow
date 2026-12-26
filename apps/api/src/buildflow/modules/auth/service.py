import hashlib
import logging
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from buildflow.core.config import settings
from buildflow.core.exceptions import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from buildflow.core.security import verify_password
from buildflow.modules.auth.models import RefreshToken
from buildflow.modules.users.models import User
from buildflow.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UserRepository(db)

    def authenticate_user(
        self,
        email: str,
        password: str,
    ) -> User:
        user = self.repository.get_by_email(email.lower())

        if not user:
            logger.warning("Login failed: account not found")
            raise InvalidCredentialsError("Invalid email or password")

        if not user.is_active:
            logger.warning(
                "Login failed: inactive account | User ID: %s",
                user.id,
            )
            raise InvalidCredentialsError("Invalid email or password")

        if not verify_password(password, user.hashed_password):
            logger.warning(
                "Login failed: invalid password | User ID: %s",
                user.id,
            )
            raise InvalidCredentialsError("Invalid email or password")

        logger.info("Login successful | User ID: %s", user.id)
        return user

    @staticmethod
    def _hash_refresh_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create_refresh_token(self, user_id: int) -> str:
        raw_token = secrets.token_urlsafe(32)

        token_record = RefreshToken(
            user_id=user_id,
            token_hash=self._hash_refresh_token(raw_token),
            expires_at=datetime.now(UTC)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        self.db.add(token_record)
        self.db.commit()

        logger.info("Refresh token created | User ID: %s", user_id)
        return raw_token

    def rotate_refresh_token(self, raw_token: str) -> tuple[int, str]:
        token_hash = self._hash_refresh_token(raw_token)
        now = datetime.now(UTC)

        token_record = self.db.scalar(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > now,
            )
        )

        if not token_record:
            logger.warning("Refresh failed: invalid or expired token")
            raise InvalidRefreshTokenError("Invalid or expired refresh token")

        user = self.db.get(User, token_record.user_id)

        if not user or not user.is_active:
            token_record.revoked_at = now
            self.db.commit()
            raise InvalidRefreshTokenError("Invalid or expired refresh token")

        # Revoke the old token before issuing a new one.
        token_record.revoked_at = now

        new_raw_token = secrets.token_urlsafe(32)
        new_token_record = RefreshToken(
            user_id=user.id,
            token_hash=self._hash_refresh_token(new_raw_token),
            expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        self.db.add(new_token_record)
        self.db.commit()

        logger.info("Refresh token rotated | User ID: %s", user.id)

        return user.id, new_raw_token

    def revoke_refresh_token(self, raw_token: str | None) -> None:
        if not raw_token:
            return

        token_hash = self._hash_refresh_token(raw_token)

        token_record = self.db.scalar(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
            )
        )

        if token_record:
            token_record.revoked_at = datetime.now(UTC)
            self.db.commit()
            logger.info(
                "Refresh token revoked | User ID: %s",
                token_record.user_id,
            )
