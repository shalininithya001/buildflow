import logging

from sqlalchemy.orm import Session

from buildflow.core.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCurrentPasswordError,
    UserNotFoundError,
)
from buildflow.core.security import hash_password, verify_password
from buildflow.modules.users.models import User
from buildflow.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, db: Session):
        self.db = db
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
        self.db.commit()
        self.db.refresh(user)

        logger.info("User registration successful | User ID: %s", user.id)

        return user

    def update_profile(
        self,
        user_id: int,
        full_name: str,
        email: str,
    ) -> User:
        user = self.repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError()

        existing_user = self.repository.get_by_email(email.lower())

        if existing_user and existing_user.id != user_id:
            raise EmailAlreadyRegisteredError("Email already registered")

        user.full_name = full_name.strip()
        user.email = email.lower()

        self.db.commit()
        self.db.refresh(user)

        return user

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
    ) -> None:
        user = self.repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError()

        if not verify_password(current_password, user.hashed_password):
            raise InvalidCurrentPasswordError("Current password is incorrect")

        user.hashed_password = hash_password(new_password)

        self.db.commit()
