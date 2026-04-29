"""User repository."""
from typing import List, Optional, Sequence
from uuid import UUID

from sqlalchemy import select

from app.models.enums import UserRole
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def get_by_github_username(self, username: str) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.github_username == username)
        )
        return result.scalar_one_or_none()

    async def get_by_role(
        self, role: UserRole, limit: int = 100, offset: int = 0
    ) -> Sequence[User]:
        result = await self.session.execute(
            select(User).where(User.role == role).limit(limit).offset(offset)
        )
        return result.scalars().all()

    async def get_active_users(self, ids: List[UUID]) -> List[User]:
        if not ids:
            return []
        result = await self.session.execute(
            select(User).where(User.id.in_(ids), User.is_active.is_(True))
        )
        return list(result.scalars().all())

    async def list_all_active(self) -> List[User]:
        result = await self.session.execute(select(User).where(User.is_active.is_(True)))
        return list(result.scalars().all())
