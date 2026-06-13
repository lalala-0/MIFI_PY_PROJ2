# Bot Service

Сервис Telegram бота для двухсервисной системы LLM-консультаций.

## Функции

- приём сообщений от пользователей Telegram
- валидация JWT токенов (без обращения к Auth Service)
- асинхронная обработка LLM запросов через Celery + RabbitMQ
- хранение токенов в Redis
- отправка ответов от LLM через OpenRouter

## Структура

```
bot_service/
├── app/
│   ├── __init__.py
│   ├── main.py               # FastAPI приложение (health check)
│   ├── bot/                  # обработчики команд и диспетчер
│   ├── core/                 # конфигурация, JWT, исключения
│   ├── infra/                # Redis и Celery
│   ├── services/             # OpenRouter клиент
│   └── tasks/                # Celery задачи
├── tests/                    # unit и интеграционные тесты
├── .env                      # переменные окружения
├── .env.example
├── Dockerfile.api            # для FastAPI (health check)
├── Dockerfile.bot            # для Telegram бота
├── Dockerfile.celery         # для Celery worker
├── pyproject.toml
├── pytest.ini
├── run_bot.py                # точка входа для бота
└── README.md
```

## Быстрый запуск

### 1. Установка зависимостей

```bash
uv sync
```

### 2. Настройка окружения

Скопируйте `.env.example` в `.env` и заполните:

```env
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
JWT_SECRET=your_secret_key_min_32_chars
REDIS_URL=redis://localhost:6379/0
RABBITMQ_URL=amqp://guest:guest@localhost:5672//
OPENROUTER_API_KEY=ваш_ключ
```

> **Важно:** `JWT_SECRET` должен совпадать с Auth Service.

### 3. Запуск инфраструктуры

```bash
# Redis
docker run -d -p 6379:6379 --name redis redis

# RabbitMQ
docker run -d -p 5672:5672 -p 15672:15672 --name rabbitmq rabbitmq:management
```

### 4. Запуск сервиса

```bash
# Терминал 1: Celery worker
uv run celery -A app.infra.celery_app worker --loglevel=info

# Терминал 2: Telegram бот
uv run python run_bot.py

# Терминал 3: FastAPI (health check)
uv run uvicorn app.main:app --port 8001
```

## Тестирование

```bash
# все тесты
uv run pytest

# с покрытием
uv run pytest --cov=app --cov-report=term-missing
```

- `tests/test_jwt.py` – модульные тесты JWT
- `tests/test_handlers.py` – мок-тесты обработчиков (fakeredis, мок Celery)
- `tests/test_openrouter.py` – интеграционные тесты OpenRouter (respx)

## Линтер и форматтер (Ruff)

```bash
uv run ruff check .
uv run ruff check --fix .
uv run ruff format .
```

Конфигурация в `pyproject.toml`.

## Переменные окружения

| Переменная | Описание | Пример |
|------------|----------|--------|
| `TELEGRAM_BOT_TOKEN` | токен от BotFather | `123456:ABCdef` |
| `JWT_SECRET` | секрет для JWT (общий с Auth) | `supersecret` |
| `JWT_ALG` | алгоритм JWT | `HS256` |
| `REDIS_URL` | URL подключения к Redis | `redis://localhost:6379/0` |
| `RABBITMQ_URL` | URL подключения к RabbitMQ | `amqp://guest:guest@localhost:5672//` |
| `OPENROUTER_API_KEY` | API ключ OpenRouter | `sk-or-v1-xxx` |
| `OPENROUTER_MODEL` | модель LLM | `stepfun/step-3.5-flash:free` |
| `ENV` | окружение (`local`, `prod`) | `local` |

