from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import BaseHTTPException
from app.db.base import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Старт и стоп приложения"""
    # Запуск: создаем таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(f"{settings.APP_NAME} started")
    yield
    # Остановка: закрываем соединения
    await engine.dispose()
    print(f"{settings.APP_NAME} stopped")


def create_app() -> FastAPI:
    """Создание FastAPI приложения"""
    app = FastAPI(
        title=settings.APP_NAME,
        description="Сервис аутентификации и выдачи JWT токенов",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs"
    )

    # Глобальный обработчик наших исключений
    @app.exception_handler(BaseHTTPException)
    async def base_http_exception_handler(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=exc.headers
        )

    # Подключаем роутеры
    app.include_router(api_router, prefix="/api/v1")

    # Health check
    @app.get("/health")
    async def health_check():
        return {"status": "ok", "service": settings.APP_NAME}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
