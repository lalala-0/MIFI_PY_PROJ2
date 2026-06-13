from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения для Auth Service"""

    # App config
    APP_NAME: str = "auth-service"
    ENV: str = "local"
    DEBUG: bool = True

    # JWT config
    JWT_SECRET: str = "change_me_super_secret"
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Database config
    SQLITE_PATH: str = "./auth.db"

    @property
    def DATABASE_URL_ASYNC(self) -> str:
        """Возвращает асинхронную строку подключения к БД"""
        return f"sqlite+aiosqlite:///{self.SQLITE_PATH}"

    # Настройки CORS
    CORS_ORIGINS: list[str] = Field(default=["*"])

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # Игнорируем лишние переменные в .env
    )


settings = Settings()


if __name__ == "__main__":
    # Для отладки: выводим все настройки при запуске
    print("Auth Service Settings:")
    for key, value in settings.model_dump().items():
        print(f"{key}: {value}")

