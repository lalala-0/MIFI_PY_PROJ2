import httpx
import pytest
import respx
from httpx import Response

from app.core.config import settings
from app.services.openrouter_client import OpenRouterClient


class TestOpenRouterClient:
    """Интеграционные тесты клиента OpenRouter (без реального интернета)"""

    @pytest.mark.asyncio
    async def test_call_chat_completion_success(self):
        """Позитив: успешный ответ от OpenRouter"""
        mock_response = {
            "choices": [
                {
                    "message": {
                        "content": "Привет! Это тестовый ответ от LLM."
                    }
                }
            ]
        }

        # Используем respx для мока конкретного URL
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

        with respx.mock:
            # Мокаем POST запрос на нужный URL
            mock_route = respx.post(url).mock(
                return_value=Response(200, json=mock_response)
            )

            client = OpenRouterClient()
            result = await client.call_chat_completion("Тестовый запрос")

            assert result == "Привет! Это тестовый ответ от LLM."
            assert mock_route.called

    @pytest.mark.asyncio
    async def test_call_chat_completion_http_error(self):
        """Негатив: ошибка HTTP (например, 401)"""
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

        with respx.mock:
            mock_route = respx.post(url).mock(
                return_value=Response(401, json={"error": "Unauthorized"})
            )

            client = OpenRouterClient()
            result = await client.call_chat_completion("Тест")

            assert "Ошибка OpenRouter: 401" in result
            assert mock_route.called

    @pytest.mark.asyncio
    async def test_call_chat_completion_timeout(self):
        """Негатив: таймаут запроса"""
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

        with respx.mock:
            # Мокаем таймаут
            respx.post(url).mock(side_effect=httpx.TimeoutException("Timeout"))

            client = OpenRouterClient()
            result = await client.call_chat_completion("Тест")

            assert "Ошибка запроса" in result

    @pytest.mark.asyncio
    async def test_call_chat_completion_malformed_response(self):
        """Негатив: ответ без нужной структуры"""
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"
        mock_response = {"something": "else"}

        with respx.mock:
            respx.post(url).mock(return_value=Response(200, json=mock_response))

            client = OpenRouterClient()
            result = await client.call_chat_completion("Тест")

            assert result == "Нет choices в ответе"
