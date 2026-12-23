import logging

from sqlalchemy.orm import Session

from api.core.security import verify_password
from api.modules.users.models import User
from api.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class InvalidCredentialsError(Exception):
    pass


class AuthService:
    def __init__(self, db: Session):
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
