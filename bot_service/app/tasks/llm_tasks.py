import asyncio
import logging

from aiogram import Bot

from app.core.config import settings
from app.infra.celery_app import celery_app
from app.services.openrouter_client import OpenRouterClient

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Вспомогательная функция для запуска async кода в Celery worker"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def _send_telegram_message(
    chat_id: int, text: str, parse_mode: str | None = None
) -> None:
    """
    Отправляет сообщение в Telegram.
    Гарантирует закрытие HTTP сессии.
    """
    async with Bot(token=settings.TELEGRAM_BOT_TOKEN) as bot:
        await bot.send_message(chat_id=chat_id, text=text, parse_mode=parse_mode)


@celery_app.task(bind=True, name="app.tasks.llm_tasks.llm_request")
def llm_request(self, tg_chat_id: int, prompt: str) -> dict:
    """
    Celery задача для асинхронной обработки LLM запроса.
    """
    logger.info(f"Starting LLM task {self.request.id} for chat {tg_chat_id}")

    try:
        # Вызов OpenRouter
        client = OpenRouterClient()

        logger.debug(f"Calling OpenRouter API for chat {tg_chat_id}")
        response_text = _run_async(client.call_chat_completion(prompt))

        if not response_text:
            logger.error(f"Empty response from OpenRouter for chat {tg_chat_id}")
            response_text = "Не удалось получить ответ от LLM. Попробуйте позже."

        logger.debug(
            f"Got response from OpenRouter: {len(response_text)} chars "
            f"for chat {tg_chat_id}"
        )

        # Отправка сообщения в Telegram
        if not settings.TELEGRAM_BOT_TOKEN:
            error_msg = "TELEGRAM_BOT_TOKEN not configured"
            logger.error(error_msg)
            return {"status": "error", "error": error_msg}

        logger.debug(f"Sending message to telegram chat {tg_chat_id}")
        _run_async(_send_telegram_message(chat_id=tg_chat_id, text=response_text))

        logger.info(
            f"Successfully processed LLM task {self.request.id} "
            f"for chat {tg_chat_id}"
        )

        return {"status": "success", "response": response_text[:100] + "..."}

    except Exception as e:
        error_msg = f"Error in llm_request task: {str(e)}"
        logger.exception(error_msg)

        # Пытаемся отправить сообщение об ошибке пользователю
        try:
            if settings.TELEGRAM_BOT_TOKEN:
                error_text = (
                    "<b>Ошибка при обработке запроса</b>\\n\\n"
                    "Пожалуйста, попробуйте позже."
                )
                _run_async(
                    _send_telegram_message(
                        chat_id=tg_chat_id,
                        text=error_text,
                        parse_mode="HTML",
                    )
                )
        except Exception as send_error:
            logger.error(f"Failed to send error message: {send_error}")

        return {"status": "error", "error": str(e)}

