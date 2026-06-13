from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.security import decode_token
from app.db.session import get_db
from app.repositories.users import UserRepository
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_user_repo(
    session: AsyncSession = Depends(get_db)
) -> UserRepository:
    return UserRepository(session)


async def get_auth_uc(
    user_repo: UserRepository = Depends(get_user_repo)
) -> AuthUseCase:
    return AuthUseCase(user_repo)


async def get_current_user_id(
    token: str = Depends(oauth2_scheme)
) -> int:
    try:
        payload = decode_token(token)
        return int(payload["sub"])
    except (InvalidTokenError, TokenExpiredError, Exception) as e:
        raise HTTPException(status_code=401, detail="Invalid token") from e


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_uc: AuthUseCase = Depends(get_auth_uc),
) -> UserPublic:
    user_id = await get_current_user_id(token)
    return await auth_uc.get_profile(user_id)
