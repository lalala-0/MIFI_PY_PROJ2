
import httpx

from app.core.config import settings


class OpenRouterClient:
    """Клиент для работы с OpenRouter API"""

    def __init__(self):
        self.base_url = settings.OPENROUTER_BASE_URL
        self.api_key = settings.OPENROUTER_API_KEY
        self.model = settings.OPENROUTER_MODEL

    async def call_chat_completion(self, prompt: str) -> str | None:
        """Вызов OpenRouter API для получения ответа от LLM"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": settings.OPENROUTER_SITE_URL,
            "X-Title": settings.OPENROUTER_APP_NAME,
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )

                if response.status_code != 200:
                    return f"Ошибка OpenRouter: {response.status_code}"

                data = response.json()

                # Извлекаем текст ответа
                if "choices" in data and len(data["choices"]) > 0:
                    message = data["choices"][0].get("message", {})
                    return message.get("content", "Нет текста в ответе")

                return "Нет choices в ответе"
        except httpx.RequestError as e:
            return f"Ошибка запроса: {str(e)}"
        except Exception as e:
            return f"Ошибка: {str(e)}"
