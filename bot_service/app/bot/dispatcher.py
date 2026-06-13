from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.handlers import router
from app.core.config import settings


def create_dispatcher(bot: Bot = None) -> tuple[Bot, Dispatcher]:
    """Создает и настраивает экземпляры Bot и Dispatcher."""
    if bot is None:
        bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(router)

    return bot, dp
