
from sqlalchemy.orm import Session

from api.core.security import hash_password
from api.modules.users.models import User
from api.modules.users.repository import UserRepository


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

        # 1. Check whether email already exists
        existing_user = self.repository.get_by_email(email)

        if existing_user:
            raise EmailAlreadyRegisteredError(
                "Email is already registered"
            )

        # 2. Hash the password
        hashed_password = hash_password(password)

        # 3. Save user through repository
        user = self.repository.create(
            full_name=full_name,
            email=email,
            hashed_password=hashed_password,
        )

        # 4. Return created user
        return user
