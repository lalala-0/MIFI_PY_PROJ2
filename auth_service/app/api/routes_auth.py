from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import get_auth_uc, get_current_user
from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация пользователя"
)
async def register(
    request: RegisterRequest,
    auth_uc: AuthUseCase = Depends(get_auth_uc)
):
    return await auth_uc.register(
        email=request.email,
        password=request.password,
        role=request.role
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Логин пользователя"
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_uc: AuthUseCase = Depends(get_auth_uc)
):
    return await auth_uc.login(
        email=form_data.username,
        password=form_data.password
    )


@router.get(
    "/me",
    response_model=UserPublic,
    summary="Профиль текущего пользователя"
)
async def get_me(
    current_user: UserPublic = Depends(get_current_user)
):
    return current_user
