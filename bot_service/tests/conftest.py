from unittest.mock import AsyncMock, patch

import pytest
from aiogram.types import Chat, Message, User
from fakeredis.aioredis import FakeRedis

from app.bot.handlers import router


@pytest.fixture
def fake_redis():
    """Фикстура для FakeRedis (in-memory)"""
    return FakeRedis(decode_responses=True)


@pytest.fixture
def mock_redis_client(fake_redis):
    """Подменяет get_redis на фейковый Redis"""
    with patch("app.bot.handlers.get_redis", new=AsyncMock(return_value=fake_redis)):
        yield fake_redis


@pytest.fixture
def mock_celery():
    """Подменяет llm_request.delay на мок"""
    with patch("app.tasks.llm_tasks.llm_request.delay") as mock_delay:
        yield mock_delay


@pytest.fixture
def fake_message():
    """Создаёт фейковое сообщение от aiogram"""
    message = AsyncMock(spec=Message)
    message.from_user = User(id=123456, is_bot=False, first_name="Test")
    message.chat = Chat(id=123456, type="private")
    message.text = ""
    message.answer = AsyncMock()
    return message


@pytest.fixture
def dispatcher():
    """Возвращает диспетчер с роутером (без реального бота)"""
    from aiogram import Dispatcher
    from aiogram.fsm.storage.memory import MemoryStorage
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    return dp
