from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies.auth import get_current_user
from api.dependencies.database import get_db
from api.modules.auth.schemas import (
    ChangePasswordRequest,
    ProfileUpdateRequest,
    UserResponse,
)
from api.modules.users.service import InvalidCurrentPasswordError
from api.modules.users.models import User
from api.modules.users.service import (
    EmailAlreadyRegisteredError,
    UserService,
)

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_my_profile(
    payload: ProfileUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    try:
        return UserService(db).update_profile(
            user_id=current_user.id,
            full_name=payload.full_name,
            email=str(payload.email),
        )
    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.put("/me/password")
def change_my_password(
    payload: ChangePasswordRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    try:
        UserService(db).change_password(
            user_id=current_user.id,
            current_password=payload.current_password,
            new_password=payload.new_password,
        )
        return {"message": "Password changed successfully"}

    except InvalidCurrentPasswordError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
