from datetime import UTC, datetime, timedelta
from typing import Any

from jose import jwt
from jose.exceptions import ExpiredSignatureError, JWTError
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError

# Настройка контекста для хеширования паролей
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)

def hash_password(password: str) -> str:
    """Хеширование пароля с использованием bcrypt"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка соответствия пароля и его хеша"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    user_id: int,
    role: str = "user",
    expires_delta: timedelta | None = None
) -> str:
    """Создание JWT access token"""
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    now = datetime.now(UTC)

    payload = {
        "sub": str(user_id), # идентификатор пользователя
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }

    return jwt.encode(payload,
                      settings.JWT_SECRET,
                      algorithm=settings.JWT_ALG)



def decode_token(token: str) -> dict[str, Any]:
    """Декодирование JWT токена и проверка его валидности"""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
            options={"verify_exp": True}
        )

        required_fields = ["sub", "role", "iat", "exp"]
        for field in required_fields:
            if field not in payload:
                raise InvalidTokenError(f"Token missing required field: {field}")

        return payload
    except ExpiredSignatureError as e:
        # Срок действия истек
        raise TokenExpiredError() from e
    except JWTError as e:
        # Ошибка подписи, неправильный формат и т.д.
        raise InvalidTokenError(f"Invalid token: {str(e)}") from e

def is_token_expired(token: str) -> bool:
    """Проверяет, истек ли срок действия токена."""
    try:
        decode_token(token)
        return False
    except TokenExpiredError:
        return True
    except InvalidTokenError:
        return True
