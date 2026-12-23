from sqlalchemy.orm import Session

from api.core.security import verify_password
from api.modules.users.models import User
from api.modules.users.repository import UserRepository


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
            raise InvalidCredentialsError("Invalid email or password")

        if not user.is_active:
            raise InvalidCredentialsError("Invalid email or password")

        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")

        return user