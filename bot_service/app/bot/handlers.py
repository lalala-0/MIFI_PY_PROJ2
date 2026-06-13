import logging

from aiogram import Router, types
from aiogram.filters import Command

from app.core.exceptions import InvalidTokenError, TokenExpiredError
from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()
logger = logging.getLogger(__name__)

@router.message(Command("token"))
async def handle_token(message: types.Message):
    """Сохраняет JWT токен в Redis для данного пользователя."""
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Использование: /token <JWT>")
        return
    jwt_token = args[1].strip()
    try:
        payload = decode_and_validate(jwt_token)
        user_id = payload["sub"]
        # Сохраняем токен в Redis: ключ "telegram:token:<tg_user_id>" -> jwt_token
        redis = await get_redis()
        await redis.set(f"telegram:token:{message.from_user.id}", jwt_token, ex=3600*24)  # на сутки
        await message.answer(f"Токен принят. Вы авторизованы как пользователь {user_id}.")
    except (InvalidTokenError, TokenExpiredError):
        await message.answer("Неверный или просроченный токен. Получите новый в Auth Service.")
    except Exception:
        logger.exception("Unexpected error in /token handler")
        await message.answer("Произошла внутренняя ошибка.")

@router.message()
async def handle_text(message: types.Message):
    """Обработка обычного текста: проверка токена, отправка задачи в Celery."""
    redis = await get_redis()
    jwt_token = await redis.get(f"telegram:token:{message.from_user.id}")
    if not jwt_token:
        await message.answer("Вы не авторизованы. Пожалуйста, получите JWT токен в Auth Service и отправьте его командой /token <jwt>")
        return
    try:
        # Валидация токена (проверка подписи и срока)
        decode_and_validate(jwt_token)
    except (InvalidTokenError, TokenExpiredError):
        await message.answer("Ваш токен истёк или недействителен. Получите новый и отправьте /token")
        # Удалим невалидный токен из Redis
        await redis.delete(f"telegram:token:{message.from_user.id}")
        return
    # Отправляем задачу в Celery
    llm_request.delay(message.from_user.id, message.text)
    await message.answer("Запрос принят, обрабатывается...")

@router.message(Command("start"))
async def handle_start(message: types.Message):
    """Приветственное сообщение"""
    await message.answer(
        "Привет! Я LLM-консультант.\n\n"
        "Для начала работы:\n"
        "1. Получите JWT токен в Auth Service\n"
        "2. Отправьте его командой: /token <токен>\n\n"
        "После авторизации просто задавайте вопросы."
    )
