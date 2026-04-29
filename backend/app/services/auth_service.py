"""Authentication and token issuance."""
from typing import Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.exceptions import AuthenticationError
from app.models.user import User
from app.repositories import UserRepository
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def authenticate(self, email: str, password: str) -> Tuple[User, str, str]:
        user = await self.repo.get_by_email(email.strip().lower())
        if not user or not user.is_active:
            raise AuthenticationError("Invalid credentials")
        if not user.hashed_password or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid credentials")
        access = self._access_for(user)
        refresh = create_refresh_token(user.id)
        return user, access, refresh

    async def refresh(self, refresh_token: str) -> Tuple[str, str]:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AuthenticationError("Invalid refresh token")
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Invalid refresh token")
        from uuid import UUID

        user = await self.repo.get_by_id(UUID(user_id))
        if not user or not user.is_active:
            raise AuthenticationError("User no longer active")
        access = self._access_for(user)
        new_refresh = create_refresh_token(user.id)
        return access, new_refresh

    @staticmethod
    def _access_for(user: User) -> str:
        return create_access_token(
            user.id,
            extra_claims={"email": user.email, "role": user.role.value},
        )

    @staticmethod
    def access_token_expires_in_seconds() -> int:
        return settings.jwt_access_token_expire_minutes * 60
