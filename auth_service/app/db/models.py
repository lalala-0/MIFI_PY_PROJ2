from datetime import datetime

from sqlalchemy import DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """
    Модель пользователя для Auth Service.
    Хранит учетные данные и информацию о пользователе.
    """
    __tablename__ = "users"

    # Основные поля
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="Email пользователя (уникальный)"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Хеш пароля (bcrypt)"
    )
    role: Mapped[str] = mapped_column(
        String(50),
        default="user",
        nullable=False,
        comment="Роль пользователя: user, admin, moderator"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Дата и время создания аккаунта"
    )

    __table_args__ = (
        Index("ix_users_email_lower", func.lower(email)),  # Индекс для case-insensitive поиска
        Index("ix_users_role", "role"),
        {"comment": "Таблица пользователей auth сервиса"}
    )

    def __repr__(self) -> str:
        """Строковое представление модели"""
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
