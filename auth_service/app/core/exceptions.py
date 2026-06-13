
from fastapi import HTTPException, status


class BaseHTTPException(HTTPException):
    """Базовое исключение для HTTP ошибок."""

    def __init__(self, status_code: int, detail: str | None = None, **kwargs):
        super().__init__(status_code=status_code, detail=detail or self.detail, **kwargs)


class UserAlreadyExistsError(BaseHTTPException):
    """Пользователь с таким email уже существует"""
    def __init__(self, email: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User with email '{email}' already exists"
        )


class InvalidCredentialsError(BaseHTTPException):
    """Неверный email или пароль"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )


class InvalidTokenError(BaseHTTPException):
    """Неверный JWT токен (невалидная подпись, поврежден и т.д.)"""
    def __init__(self, detail: str = "Invalid token"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class TokenExpiredError(BaseHTTPException):
    """Срок действия JWT токена истек"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"}
        )


class UserNotFoundError(BaseHTTPException):
    """Пользователь не найден"""
    def __init__(self, user_id: int | None = None, email: str | None = None):
        if user_id:
            detail = f"User with id '{user_id}' not found"
        elif email:
            detail = f"User with email '{email}' not found"
        else:
            detail = "User not found"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )


class PermissionDeniedError(BaseHTTPException):
    """Недостаточно прав для выполнения операции"""
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


class MissingTokenError(BaseHTTPException):
    """Отсутствует JWT токен в запросе"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )


# 5xx Server Errors

class DatabaseError(BaseHTTPException):
    """Ошибка при работе с базой данных"""
    def __init__(self, detail: str = "Database error occurred"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


