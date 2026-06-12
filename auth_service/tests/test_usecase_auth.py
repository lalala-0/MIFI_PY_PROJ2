from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    DatabaseError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.schemas.auth import TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase


class TestAuthUseCaseRegister:
    """Тесты регистрации"""

    async def test_register_success(self):
        """Позитив: успешная регистрация"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.return_value = None

        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.role = "user"
        mock_repo.create.return_value = mock_user

        usecase = AuthUseCase(mock_repo)

        with patch("app.usecases.auth.create_access_token", return_value="fake_token"):
            result = await usecase.register("test@example.com", "Test123")

        assert isinstance(result, TokenResponse)
        assert result.token_type == "bearer"
        assert result.access_token == "fake_token"
        mock_repo.get_by_email.assert_called_once_with("test@example.com")
        mock_repo.create.assert_called_once()

    async def test_register_user_already_exists(self):
        """Негатив: пользователь уже существует"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.return_value = Mock()

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(UserAlreadyExistsError):
            await usecase.register("test@example.com", "Test123")

        mock_repo.create.assert_not_called()

    async def test_register_integrity_error(self):
        """Негатив: IntegrityError"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.return_value = None
        mock_repo.create.side_effect = IntegrityError("duplicate", None, None)

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(UserAlreadyExistsError):
            await usecase.register("test@example.com", "Test123")

    async def test_register_database_error(self):
        """Негатив: ошибка БД"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.return_value = None
        mock_repo.create.side_effect = Exception("Connection failed")

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(DatabaseError):
            await usecase.register("test@example.com", "Test123")


class TestAuthUseCaseLogin:
    """Тесты логина"""

    async def test_login_success(self):
        """Позитив: успешный логин"""
        mock_repo = AsyncMock()
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.role = "user"
        mock_user.password_hash = "hashed"
        mock_repo.get_by_email.return_value = mock_user

        usecase = AuthUseCase(mock_repo)

        with patch("app.usecases.auth.verify_password", return_value=True):
            with patch("app.usecases.auth.create_access_token", return_value="fake_token"):
                result = await usecase.login("test@example.com", "Test123")

        assert isinstance(result, TokenResponse)
        assert result.access_token == "fake_token"

    async def test_login_user_not_found(self):
        """Негатив: пользователь не найден"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.return_value = None

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(InvalidCredentialsError):
            await usecase.login("test@example.com", "Test123")

    async def test_login_wrong_password(self):
        """Негатив: неверный пароль"""
        mock_repo = AsyncMock()
        mock_user = Mock()
        mock_user.password_hash = "hashed"
        mock_repo.get_by_email.return_value = mock_user

        usecase = AuthUseCase(mock_repo)

        with patch("app.usecases.auth.verify_password", return_value=False):
            with pytest.raises(InvalidCredentialsError):
                await usecase.login("test@example.com", "WrongPass")

    async def test_login_database_error(self):
        """Негатив: ошибка БД"""
        mock_repo = AsyncMock()
        mock_repo.get_by_email.side_effect = Exception("DB connection lost")

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(DatabaseError):
            await usecase.login("test@example.com", "Test123")


class TestAuthUseCaseGetProfile:
    """Тесты получения профиля"""

    async def test_get_profile_success(self):
        """Позитив: успешное получение профиля"""
        mock_repo = AsyncMock()
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.role = "user"
        mock_user.created_at = datetime.now()
        mock_repo.get_by_id.return_value = mock_user

        usecase = AuthUseCase(mock_repo)

        result = await usecase.get_profile(1)

        assert isinstance(result, UserPublic)
        assert result.id == 1
        assert result.email == "test@example.com"
        mock_repo.get_by_id.assert_called_once_with(1)

    async def test_get_profile_user_not_found(self):
        """Негатив: пользователь не найден"""
        mock_repo = AsyncMock()
        mock_repo.get_by_id.return_value = None

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(UserNotFoundError):
            await usecase.get_profile(999)

    async def test_get_profile_database_error(self):
        """Негатив: ошибка БД"""
        mock_repo = AsyncMock()
        mock_repo.get_by_id.side_effect = Exception("DB error")

        usecase = AuthUseCase(mock_repo)

        with pytest.raises(DatabaseError):
            await usecase.get_profile(1)

