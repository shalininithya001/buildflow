from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from buildflow.dependencies.auth import get_current_user
from buildflow.dependencies.database import get_db
from buildflow.modules.auth.schemas import (
    ChangePasswordRequest,
    ProfileUpdateRequest,
    UserResponse,
)
from buildflow.modules.users.models import User
from buildflow.modules.users.service import UserService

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
    return UserService(db).update_profile(
        user_id=current_user.id,
        full_name=payload.full_name,
        email=str(payload.email),
    )


@router.put("/me/password")
def change_my_password(
    payload: ChangePasswordRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    UserService(db).change_password(
        user_id=current_user.id,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )

    return {"message": "Password changed successfully"}
