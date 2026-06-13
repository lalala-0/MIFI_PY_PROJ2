import asyncio
import logging

from aiogram import Bot
from aiogram.types import BotCommand

from app.bot.dispatcher import create_dispatcher
from app.core.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def set_default_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Start the bot"),
        BotCommand(command="token", description="Set JWT token"),
    ]
    await bot.set_my_commands(commands)


async def main():
    logger.info(f"Starting {settings.APP_NAME}...")

    if not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN not set in environment")

    bot, dp = create_dispatcher()

    await set_default_commands(bot)

    logger.info("Starting polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
