from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.security import decode_token
from app.db.session import get_db
from app.repositories.users import UserRepository
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase


async def get_user_repo(
    session: AsyncSession = Depends(get_db)
) -> UserRepository:
    return UserRepository(session)


async def get_auth_uc(
    user_repo: UserRepository = Depends(get_user_repo)
) -> AuthUseCase:
    return AuthUseCase(user_repo)


async def get_current_user_id(
    authorization: Annotated[str | None, Header(alias="Authorization")] = None
) -> int:
    if not authorization:
        raise InvalidTokenError("Missing authorization header")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise InvalidTokenError("Invalid authorization header format. Expected 'Bearer <token>'")

    token = parts[1]

    try:
        payload = decode_token(token)
        return int(payload["sub"])
    except (InvalidTokenError, TokenExpiredError):
        raise
    except Exception as e:
        raise InvalidTokenError(f"Token validation failed: {str(e)}") from e


async def get_current_user(
    auth_uc: AuthUseCase = Depends(get_auth_uc),
    user_id: int = Depends(get_current_user_id)
) -> UserPublic:
    return await auth_uc.get_profile(user_id)
