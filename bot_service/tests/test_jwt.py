from datetime import datetime

import pytest
from jose import jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.jwt import decode_and_validate


class TestDecodeAndValidate:
    """Модульные тесты для функции проверки JWT"""

    def test_valid_token_returns_payload(self):
        """Позитив: валидный токен возвращает payload"""
        # Создаём тестовый токен через jose (как в Auth Service)
        now = int(datetime.now().timestamp())
        future = now + 3600
        payload = {"sub": "123", "role": "user", "iat": now, "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        result = decode_and_validate(token)

        assert result["sub"] == "123"
        assert result["role"] == "user"

    def test_expired_token_raises_error(self):
        """Негатив: истекший токен вызывает TokenExpiredError"""
        now = int(datetime.now().timestamp())
        expired = now - 3600
        payload = {"sub": "123", "role": "user", "iat": expired, "exp": expired + 60}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(TokenExpiredError):
            decode_and_validate(token)

    def test_invalid_token_raises_error(self):
        """Негатив: мусорная строка вызывает InvalidTokenError"""
        with pytest.raises(InvalidTokenError):
            decode_and_validate("totally.invalid.token")

    def test_token_missing_sub_raises_error(self):
        """Негатив: токен без поля sub вызывает InvalidTokenError"""
        now = int(datetime.now().timestamp())
        future = now + 3600
        payload = {"role": "user", "iat": now, "exp": future}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

        with pytest.raises(InvalidTokenError, match="Missing 'sub' claim"):
            decode_and_validate(token)
