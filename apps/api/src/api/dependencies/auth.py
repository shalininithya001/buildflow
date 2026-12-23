
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from api.core.jwt import verify_access_token
from api.dependencies.database import get_db
from api.modules.users.models import User
from api.modules.users.repository import UserRepository


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    try:
        user_id = verify_access_token(credentials.credentials)
    except InvalidTokenError:
        raise credentials_exception

    user_repository = UserRepository(db)
    user = user_repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise credentials_exception

    return user
