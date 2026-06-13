from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import settings
from app.core.exceptions import (  # можно создать свои исключения
    InvalidTokenError,
    TokenExpiredError,
)


def decode_and_validate(token: str) -> dict:
    """Декодирует JWT, проверяет подпись и срок действия."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
            options={"verify_exp": True}
        )
        if "sub" not in payload:
            raise InvalidTokenError("Missing 'sub' claim")
        return payload
    except ExpiredSignatureError as e:
        raise TokenExpiredError() from e
    except JWTError as e:
        raise InvalidTokenError(f"Invalid token: {str(e)}") from e

