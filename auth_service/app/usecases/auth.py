from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    DatabaseError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.users import UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserPublic


class AuthUseCase:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, email: str, password: str, role: str = "user") -> TokenResponse:
        # Проверяем существование пользователя
        existing_user = await self.user_repo.get_by_email(email)
        if existing_user:
            raise UserAlreadyExistsError(email)

        # Хешируем пароль и создаем пользователя
        password_hash = hash_password(password)

        try:
            user = await self.user_repo.create(
                email=email,
                password_hash=password_hash,
                role=role
            )
        except IntegrityError as e:
            raise UserAlreadyExistsError(email) from e
        except Exception as e:
            raise DatabaseError(f"Failed to create user: {str(e)}") from e

        access_token = create_access_token(user_id=user.id, role=user.role)

        return TokenResponse(access_token=access_token, token_type="bearer")


    async def login(self, email: str, password: str) -> TokenResponse:
        try:
            user = await self.user_repo.get_by_email(email)
        except Exception as e:
            raise DatabaseError(f"Failed to fetch user: {str(e)}") from e

        if not user:
            raise InvalidCredentialsError()

        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        access_token = create_access_token(user_id=user.id, role=user.role)

        return TokenResponse(access_token=access_token, token_type="bearer")


    async def get_profile(self, user_id: int) -> UserPublic:
        try:
            user = await self.user_repo.get_by_id(user_id)
        except Exception as e:
            raise DatabaseError(f"Failed to fetch user: {str(e)}") from e

        if not user:
            raise UserNotFoundError(user_id=user_id)

        return UserPublic(
            id=user.id,
            email=user.email,
            role=user.role,
            created_at=user.created_at,
        )
