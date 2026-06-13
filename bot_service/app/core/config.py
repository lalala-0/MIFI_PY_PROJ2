from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения для Bot Service"""

    # App config
    APP_NAME: str = "bot-service"
    ENV: str = "local"
    DEBUG: bool = True

    # Telegram config
    TELEGRAM_BOT_TOKEN: str = ""  # будет прочитано из .env

    # JWT config (shared with Auth Service)
    JWT_SECRET: str = "change_me_super_secret"
    JWT_ALG: str = "HS256"

    # Redis config
    REDIS_URL: str = "redis://redis:6379/0"

    # RabbitMQ config
    RABBITMQ_URL: str = "amqp://guest:guest@rabbitmq:5672//"

    # Celery config
    CELERY_BROKER_URL: str | None = None
    CELERY_RESULT_BACKEND: str | None = None

    # OpenRouter config
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "stepfun/step-3.5-flash:free"
    OPENROUTER_SITE_URL: str = "https://example.com"
    OPENROUTER_APP_NAME: str = "bot-service"

    def model_post_init(self, __context):
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = self.RABBITMQ_URL
        if not self.CELERY_RESULT_BACKEND:
            self.CELERY_RESULT_BACKEND = self.REDIS_URL

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()


if __name__ == "__main__":
    # Для отладки: выводим все настройки при запуске
    print("Bot Service Settings:")
    for key, value in settings.model_dump().items():
        print(f"{key}: {value}")

