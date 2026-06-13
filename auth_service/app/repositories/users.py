
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, email: str, password_hash: str, role: str = "user") -> User:
        user = User(
            email=email.lower(),
            password_hash=password_hash,
            role=role
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100, role: str | None = None) -> list[User]:
        query = select(User)
        if role:
            query = query.where(User.role == role)
        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_role(self, user_id: int, new_role: str) -> User | None:
        user = await self.get_by_id(user_id)
        if not user:
            return None
        user.role = new_role
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def delete(self, user_id: int) -> bool:
        # Проверяем существование пользователя
        user = await self.get_by_id(user_id)
        if not user:
            return False

        # Удаляем
        await self.session.execute(
            delete(User).where(User.id == user_id)
        )
        await self.session.flush()
        return True

    async def exists_by_email(self, email: str) -> bool:
        result = await self.session.execute(
            select(User.id).where(User.email == email.lower())
        )
        return result.first() is not None
