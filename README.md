# Двухсервисная система LLM-консультаций

## Описание проекта

Проект представляет собой распределённую систему из двух независимых сервисов:

1. **Auth Service** (FastAPI) — отвечает за регистрацию, аутентификацию и выдачу JWT-токенов ([auth_service readme](auth_service/README.md))
2. **Bot Service** (aiogram + Celery) — Telegram-бот для консультаций с LLM через OpenRouter ([bot_service readme](bot_service/README.md))

Ключевая идея: бот не знает о пользователях и паролях, он доверяет только JWT-токену, выданному Auth Service.

## Архитектура

Система состоит из двух независимых сервисов:

**Auth Service (порт 8000)**
- Отвечает за регистрацию и аутентификацию пользователей
- Выпускает JWT-токены с полями sub (user_id), role, iat, exp
- Хранит пользователей в SQLite с хешированием паролей (bcrypt)

**Bot Service**
- Telegram-бот (aiogram) принимает сообщения от пользователей
- FastAPI приложение (порт 8001) предоставляет healthcheck
- Redis хранит JWT-токены, привязанные к Telegram user_id
- При получении вопроса бот отправляет задачу в RabbitMQ
- Celery worker забирает задачу, вызывает OpenRouter и отправляет ответ

**Коммуникация:**
- Auth Service -> Bot Service: JWT-токен (независимо, через пользователя)
- Bot -> RabbitMQ -> Celery -> OpenRouter: асинхронная обработка LLM-запросов

## Запуск проекта

### Требования

- Python >= 3.11
- Docker и Docker Compose (для RabbitMQ и Redis)
- uv (пакетный менеджер)

### 1. Клонирование репозитория

```bash
git clone https://github.com/lalala-0/MIFI_PY_PROJ2.git
cd MIFI_PY_PROJ2
```

### 2. Настройка окружения

Создайте файлы `.env` в каждой папке сервиса.


**`auth_service/.env`:**
```env
APP_NAME=auth-service
ENV=local
JWT_SECRET=your_super_secret_key
JWT_ALG=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
SQLITE_PATH=./auth.db
```

**`bot_service/.env`:**
```env
APP_NAME=bot-service
ENV=local
TELEGRAM_BOT_TOKEN=ваш_токен
JWT_SECRET=your_super_secret_key
JWT_ALG=HS256
REDIS_URL=redis://redis:6379/0
RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672//
OPENROUTER_API_KEY=ваш_ключ
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=nvidia/nemotron-3-ultra-550b-a55b:free
OPENROUTER_SITE_URL=https://example.com
OPENROUTER_APP_NAME=bot-service
```

> Важно: JWT_SECRET должен быть одинаковым в обоих файлах .env.

### 3. Запуск через Docker Compose

```bash
docker-compose up -d --build
```

Сервисы будут доступны:
- Auth Service Swagger: http://localhost:8000/docs
- Bot Service Health: http://localhost:8001/health
- RabbitMQ UI: http://localhost:15672 (guest/guest)

![Запущенные контейнеры](imgs/docker.png)

### 4. Локальный запуск (без Docker)

```bash
# Терминал 1: Redis
docker run -d -p 6379:6379 --name redis redis

# Терминал 2: RabbitMQ
docker run -d -p 5672:5672 -p 15672:15672 --name rabbitmq rabbitmq:management

# Терминал 3: Celery worker
cd bot_service
uv run celery -A app.infra.celery_app worker --loglevel=info

# Терминал 4: Telegram бот
cd bot_service
uv run python run_bot.py

# Терминал 5: Auth Service
cd auth_service
uv run uvicorn app.main:app --port 8000
```

## Пользовательский сценарий

1. **Регистрация в Auth Service** (Swagger: `http://localhost:8000/docs`)
   - POST `/auth/register` с email вида `фамилия@email.com`
   ![alt text](imgs/register.png)

   - POST `/auth/login` для получения JWT-токена
![alt text](imgs/auth_window.png)
![alt text](imgs/auth_login.png)

   - GET `/auth/me` для получения профиля пользователя
![alt text](imgs/me.png)

   - `GET /health` (демонстрация эндпоинта подтверждающего активность сервиса)
![alt text](imgs/health.png)

2. **Авторизация в Telegram боте**
   - Отправить команду: `/start`. Бот ответит: "Вы не авторизованы. Пожалуйста, получите JWT токен в Auth Service и отправьте его командой /token <jwt>".
   - Отправить команду: `/token <JWT-токен>`. В случае успешной авторизации бот ответит: "Токен принят. Вы авторизованы как пользователь <user_id>."

3. **Консультация с LLM**
   - Отправить любое текстовое сообщение
   - Бот ответит "Запрос принят", затем придёт ответ от LLM

Примеры переписки с ботом:

![alt text](imgs/llm-consultation.png)

![alt text](imgs/llm-token-err.png)

## Тестирование

```bash
# Auth Service
cd auth_service
uv run pytest -v
uv run pytest --cov=app --cov-report=term-missing
```
![Тесты auth-service](imgs/auth_tests.png)

```bash
# Bot Service
cd bot_service
uv run pytest -v
uv run pytest --cov=app --cov-report=term-missing
```

![Тесты bot-service](imgs/bot_tests.png)

## Структура проекта

```
python-final-project/
├── auth_service/           # Сервис аутентификации
│   ├── app/
│   │   ├── api/           # эндпоинты и зависимости
│   │   ├── core/          # конфигурация, безопасность, исключения
│   │   ├── db/            # модели и сессия БД
│   │   ├── repositories/  # слой доступа к данным
│   │   ├── schemas/       # Pydantic схемы
│   │   └── usecases/      # бизнес-логика
│   ├── tests/             # тесты
│   └── .env
├── bot_service/           # Сервис Telegram бота
│   ├── app/
│   │   ├── bot/           # обработчики команд
│   │   ├── core/          # конфигурация, JWT
│   │   ├── infra/         # Redis, Celery
│   │   ├── services/      # OpenRouter клиент
│   │   └── tasks/         # Celery задачи
│   ├── tests/             # тесты
│   └── .env
├── docker-compose.yml
└── README.md
```

### RabbitMQ 

![alt text](imgs/queues.png)

![alt text](imgs/consumers.png)


