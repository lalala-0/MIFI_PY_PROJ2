```markdown
# Auth Service

Сервис аутентификации и выдачи JWT токенов для двухсервисной системы LLM-консультаций.

## Функции

- регистрация пользователя
- вход (логин) с выдачей JWT
- получение профиля по токену
- хеширование паролей (bcrypt)

## Структура

```
auth_service/
├── app/
│   ├── api/            # маршруты и зависимости
│   ├── core/           # конфигурация, безопасность, исключения
│   ├── db/             # модели и сессия БД
│   ├── repositories/   # слой доступа к данным
│   ├── schemas/        # Pydantic схемы
│   └── usecases/       # бизнес-логика
├── tests/              # unit и интеграционные тесты
├── .env                # переменные окружения
├── pyproject.toml
└── pytest.ini
```

## Быстрый запуск

### 1. Установка зависимостей

```bash
uv sync
```

### 2. Настройка окружения

Скопируйте `.env.example` в `.env` и заполните:

```env
JWT_SECRET=your_secret_key_min_32_chars
SQLITE_PATH=./auth.db
```

### 3. Запуск

```bash
uv run uvicorn app.main:app --reload --port 8000
```

Swagger: http://localhost:8000/docs

## Тестирование

```bash
# все тесты
uv run pytest

# с покрытием
uv run pytest --cov=app --cov-report=term-missing
```

- `tests/test_unit_security.py` – хеширование и JWT
- `tests/test_usecase_auth.py` – бизнес-логика (с моками)
- `tests/test_integration_auth.py` – HTTP сценарии (in-memory БД)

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
| `JWT_SECRET` | секрет для подписи токенов | `supersecret` |
| `JWT_ALG` | алгоритм JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | время жизни токена | `60` |
| `SQLITE_PATH` | путь к файлу БД | `./auth.db` |
| `ENV` | окружение (`local`, `prod`) | `local` |
