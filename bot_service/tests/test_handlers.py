from unittest.mock import patch

from app.bot.handlers import handle_start, handle_text, handle_token
from app.core.exceptions import InvalidTokenError, TokenExpiredError


class TestTokenHandler:
    """Тесты команды /token"""

    async def test_token_saves_to_redis(self, fake_message, mock_redis_client, mock_celery):
        """Позитив: токен сохраняется в Redis"""
        fake_message.text = "/token eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.valid"
        fake_message.split = lambda maxsplit=1: ["/token", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.valid"]

        # Мокаем decode_and_validate, чтобы не зависеть от реального JWT
        with patch("app.bot.handlers.decode_and_validate") as mock_decode:
            mock_decode.return_value = {"sub": "123"}
            await handle_token(fake_message)

        # Проверяем, что токен сохранён в Redis
        key = f"telegram:token:{fake_message.from_user.id}"
        saved_token = await mock_redis_client.get(key)
        assert saved_token is not None
        assert "valid" in saved_token

        # Проверяем, что пользователю отправлен ответ
        fake_message.answer.assert_called_once()
        assert "Токен принят" in fake_message.answer.call_args[0][0]

    async def test_token_invalid_shows_error(self, fake_message, mock_redis_client):
        """Негатив: неверный токен → сообщение об ошибке"""
        fake_message.text = "/token invalid.token"
        fake_message.split = lambda maxsplit=1: ["/token", "invalid.token"]

        with patch("app.bot.handlers.decode_and_validate") as mock_decode:
            mock_decode.side_effect = InvalidTokenError("bad token")
            await handle_token(fake_message)

        fake_message.answer.assert_called_once()
        assert "Неверный или просроченный токен" in fake_message.answer.call_args[0][0]

        # Проверяем, что ничего не сохранилось
        key = f"telegram:token:{fake_message.from_user.id}"
        saved = await mock_redis_client.get(key)
        assert saved is None


class TestTextHandler:
    """Тесты обработки обычного текста"""

    async def test_no_token_asks_auth(self, fake_message, mock_redis_client, mock_celery):
        """Негатив: токена нет → просим авторизоваться"""
        fake_message.text = "Hello"

        # Redis пуст
        await handle_text(fake_message)

        fake_message.answer.assert_called_once()
        assert "не авторизованы" in fake_message.answer.call_args[0][0]
        mock_celery.assert_not_called()

    async def test_valid_token_sends_celery_task(self, fake_message, mock_redis_client, mock_celery):
        """Позитив: токен есть → задача в Celery"""
        fake_message.text = "Hello"
        # Сохраняем токен в Redis заранее
        jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.valid"
        key = f"telegram:token:{fake_message.from_user.id}"
        await mock_redis_client.set(key, jwt_token)

        with patch("app.bot.handlers.decode_and_validate") as mock_decode:
            mock_decode.return_value = {"sub": "123"}  # валидный
            await handle_text(fake_message)

        mock_celery.assert_called_once_with(fake_message.from_user.id, "Hello")
        fake_message.answer.assert_called_once()
        assert "Запрос принят" in fake_message.answer.call_args[0][0]

    async def test_expired_token_deleted_and_asks_new(self, fake_message, mock_redis_client, mock_celery):
        """Негатив: истекший токен → удаляем, просим новый"""
        fake_message.text = "Hello"
        key = f"telegram:token:{fake_message.from_user.id}"
        await mock_redis_client.set(key, "expired_token")

        with patch("app.bot.handlers.decode_and_validate") as mock_decode:
            mock_decode.side_effect = TokenExpiredError()
            await handle_text(fake_message)

        # Токен должен быть удалён из Redis
        saved = await mock_redis_client.get(key)
        assert saved is None

        fake_message.answer.assert_called_once()
        assert "токен истёк" in fake_message.answer.call_args[0][0]
        mock_celery.assert_not_called()


class TestStartHandler:
    async def test_start_returns_welcome(self, fake_message, mock_redis_client):
        """Тест команды /start"""
        fake_message.text = "/start"
        await handle_start(fake_message)
        fake_message.answer.assert_called_once()
        assert "Привет" in fake_message.answer.call_args[0][0]
