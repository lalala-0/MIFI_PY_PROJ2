import asyncio
import logging

from app.bot.dispatcher import create_dispatcher
from app.core.config import settings

logging.basicConfig(level=logging.INFO)


async def main():
    bot, dp = create_dispatcher()
    print(f"Бот {settings.APP_NAME} запущен")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
