from datetime import datetime

import pytest
from jose import jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.security import create_access_token, decode_token, hash_password, verify_password


class TestPasswordHashing:
    """Тесты хеширования паролей (чистые функции, без БД)"""

    def test_hash_password_returns_different_string(self):
        """Позитив: хеш не равен исходному паролю"""
        password = "Test123"
        hashed = hash_password(password)

        assert hashed != password
        assert isinstance(hashed, str)
        assert len(hashed) > 20

    def test_verify_correct_password_returns_true(self):
        """Позитив: верный пароль проходит проверку"""
        password = "Test123"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True

    def test_verify_wrong_password_returns_false(self):
        """Негатив: неверный пароль не проходит"""
        password = "Test123"
        wrong_password = "Wrong456"
        hashed = hash_password(password)

        assert verify_password(wrong_password, hashed) is False


class TestJWTToken:
    """Тесты JWT токенов (чистые функции, без БД, без FastAPI)"""

    # === ПОЗИТИВНЫЕ ТЕСТЫ ===

    def test_create_access_token_returns_jwt(self):
        """Позитив: create_access_token возвращает JWT строку"""
        token = create_access_token(user_id=123, role="user")

        # JWT состоит из 3 частей, разделенных точками
        parts = token.split('.')
        assert len(parts) == 3

    def test_decode_token_returns_payload_with_required_fields(self):
        """Позитив: decode_token возвращает payload с sub, role, iat, exp"""
        # Создаем токен через прямую работу с jwt
        now = int(datetime.now().timestamp())
        future = now + 3600

        payload = {"sub": "123", "role": "user", "iat": now, "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        decoded = decode_token(token)

        assert "sub" in decoded
        assert "role" in decoded
        assert "iat" in decoded
        assert "exp" in decoded
        assert decoded["sub"] == "123"
        assert decoded["role"] == "user"

    # === НЕГАТИВНЫЕ ТЕСТЫ ===

    def test_decode_expired_token_raises_error(self):
        """Негатив: истекший токен вызывает TokenExpiredError"""
        now = int(datetime.now().timestamp())
        expired = now - 3600  # час назад

        payload = {"sub": "123", "role": "user", "iat": expired, "exp": expired + 60}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(TokenExpiredError):
            decode_token(token)

    def test_decode_invalid_token_raises_error(self):
        """Негатив: невалидный токен вызывает InvalidTokenError"""
        with pytest.raises(InvalidTokenError):
            decode_token("not.a.jwt.token")

    def test_decode_token_missing_sub_raises_error(self):
        """Негатив: токен без sub вызывает InvalidTokenError"""
        now = int(datetime.now().timestamp())
        future = now + 3600

        payload = {"role": "user", "iat": now, "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(InvalidTokenError, match="missing required field"):
            decode_token(token)

    def test_decode_token_missing_role_raises_error(self):
        """Негатив: токен без role вызывает InvalidTokenError"""
        now = int(datetime.now().timestamp())
        future = now + 3600

        payload = {"sub": "123", "iat": now, "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(InvalidTokenError, match="missing required field"):
            decode_token(token)

    def test_decode_token_missing_iat_raises_error(self):
        """Негатив: токен без iat вызывает InvalidTokenError"""
        now = int(datetime.now().timestamp())
        future = now + 3600

        payload = {"sub": "123", "role": "user", "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(InvalidTokenError, match="missing required field"):
            decode_token(token)

    def test_decode_token_missing_exp_raises_error(self):
        """Негатив: токен без exp вызывает InvalidTokenError"""
        now = int(datetime.now().timestamp())

        payload = {"sub": "123", "role": "user", "iat": now}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(InvalidTokenError, match="missing required field"):
            decode_token(token)

