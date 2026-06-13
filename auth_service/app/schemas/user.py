from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserPublic(BaseModel):
    id: int
    email: EmailStr
    role: str
    created_at: datetime | None = None

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    role: str | None = None


class UserListResponse(BaseModel):
    users: list[UserPublic]
    total: int
    skip: int
    limit: int
