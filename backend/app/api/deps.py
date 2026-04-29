"""FastAPI dependency providers."""
from uuid import UUID

from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.exceptions import AuthenticationError, UnauthorizedError
from app.models.enums import UserRole
from app.models.user import User
from app.repositories import UserRepository
from app.utils.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise AuthenticationError("Missing access token")
    payload = decode_token(credentials.credentials)
    if payload.get("type") != "access":
        raise AuthenticationError("Invalid token type")
    sub = payload.get("sub")
    if not sub:
        raise AuthenticationError("Invalid token payload")
    repo = UserRepository(db)
    user = await repo.get_by_id(UUID(sub))
    if not user or not user.is_active:
        raise AuthenticationError("User not found or inactive")
    return user


def require_roles(*roles: UserRole):
    async def _checker(current: User = Depends(get_current_user)) -> User:
        if roles and current.role not in roles:
            raise UnauthorizedError("Insufficient permissions for this action")
        return current

    return _checker


require_admin = require_roles(UserRole.ADMIN)
require_admin_or_manager = require_roles(UserRole.ADMIN, UserRole.MANAGER)
