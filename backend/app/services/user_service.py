"""User business logic."""
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import (
    DuplicateResourceError,
    ResourceNotFoundError,
    ValidationError,
)
from app.models.enums import UserRole
from app.models.user import User
from app.repositories import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.utils.security import hash_password


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def register_user(
        self, email: str, password: str, full_name: str, role: UserRole = UserRole.DEVELOPER
    ) -> User:
        if not password:
            raise ValidationError("Password is required")
        normalized = email.strip().lower()
        existing = await self.repo.get_by_email(normalized)
        if existing:
            raise DuplicateResourceError(f"User with email {normalized} already exists")
        user = User(
            email=normalized,
            full_name=full_name,
            hashed_password=hash_password(password),
            role=role,
            is_active=True,
        )
        await self.repo.add(user)
        await self.session.commit()
        return user

    async def create_user(self, payload: UserCreate) -> User:
        normalized = payload.email.strip().lower()
        existing = await self.repo.get_by_email(normalized)
        if existing:
            raise DuplicateResourceError("User already exists")
        hashed = hash_password(payload.password) if payload.password else None
        user = User(
            email=normalized,
            full_name=payload.full_name,
            hashed_password=hashed,
            role=payload.role,
            github_username=payload.github_username,
            avatar_url=payload.avatar_url,
            is_active=payload.is_active,
        )
        await self.repo.add(user)
        await self.session.commit()
        return user

    async def update_user(self, user_id: UUID, payload: UserUpdate) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise ResourceNotFoundError("User not found")
        data = payload.model_dump(exclude_none=True)
        for key, value in data.items():
            setattr(user, key, value)
        await self.session.flush()
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def soft_delete(self, user_id: UUID) -> None:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise ResourceNotFoundError("User not found")
        user.is_active = False
        await self.session.commit()

    async def list_users(
        self,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[User]:
        filters = {}
        if role is not None:
            filters["role"] = role
        if is_active is not None:
            filters["is_active"] = is_active
        users = await self.repo.get_all(filters=filters, limit=limit, offset=offset)
        return list(users)

    async def get_users_by_role(self, role: UserRole) -> List[User]:
        return list(await self.repo.get_by_role(role))

    async def get_user_profile(self, user_id: UUID) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise ResourceNotFoundError("User not found")
        return user

    async def get_by_email(self, email: str) -> Optional[User]:
        return await self.repo.get_by_email(email.strip().lower())
