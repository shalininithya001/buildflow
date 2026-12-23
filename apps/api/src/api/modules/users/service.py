import logging

from sqlalchemy.orm import Session

from api.core.security import hash_password
from api.modules.users.models import User
from api.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class EmailAlreadyRegisteredError(Exception):
    pass


class UserService:
    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def register_user(
        self,
        full_name: str,
        email: str,
        password: str,
    ) -> User:

        existing_user = self.repository.get_by_email(email)

        if existing_user:
            logger.warning("Registration failed: email already registered")
            raise EmailAlreadyRegisteredError("Email is already registered")

        hashed_password = hash_password(password)

        user = self.repository.create(
            full_name=full_name,
            email=email,
            hashed_password=hashed_password,
        )

        logger.info("User registration successful | User ID: %s", user.id)

        return user
