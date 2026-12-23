
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies.database import get_db
from api.modules.auth.schemas import UserRegisterRequest, UserResponse
from api.modules.users.service import (
    EmailAlreadyRegisteredError,
    UserService,
)
from api.core.config import settings
from api.core.jwt import create_access_token
from api.modules.auth.schemas import UserLoginRequest, TokenResponse
from api.modules.auth.service import AuthService, InvalidCredentialsError

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
):
    user_service = UserService(db)

    try:
        user = user_service.register_user(
            full_name=payload.full_name,
            email=str(payload.email).lower(),
            password=payload.password,
        )

        return user

    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

@router.post("/login", response_model=TokenResponse)
def login_user(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
):
    auth_service = AuthService(db)

    try:
        user = auth_service.authenticate_user(
            email=str(payload.email),
            password=payload.password,
        )

        access_token = create_access_token(user.id)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user,
        }

    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
