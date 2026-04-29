"""User routes."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_admin
from app.config.database import get_db
from app.exceptions import UnauthorizedError
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.commit import CommitOut
from app.schemas.performance import (
    PerformanceScoreOut,
    PerformanceTrendOut,
)
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.commit_service import CommitService
from app.services.performance_score_service import PerformanceScoreService
from app.services.user_service import UserService

router = APIRouter()


@router.get("", response_model=List[UserOut])
async def list_users(
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> List[User]:
    return await UserService(db).list_users(
        role=role, is_active=is_active, limit=limit, offset=offset
    )


@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> User:
    return await UserService(db).get_user_profile(user_id)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> User:
    return await UserService(db).create_user(payload)


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: UUID,
    payload: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current: User = Depends(get_current_user),
) -> User:
    if current.role != UserRole.ADMIN and current.id != user_id:
        raise UnauthorizedError("Cannot update another user's profile")
    return await UserService(db).update_user(user_id, payload)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    await UserService(db).soft_delete(user_id)
    return None


@router.get("/{user_id}/performance", response_model=Optional[PerformanceScoreOut])
async def get_user_performance(
    user_id: UUID,
    project_id: UUID = Query(..., description="Project to scope the score to"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await PerformanceScoreService(db).get_user_score(user_id, project_id)


@router.get("/{user_id}/commits", response_model=List[CommitOut])
async def get_user_commits(
    user_id: UUID,
    days: int = Query(30, ge=1, le=365),
    project_id: Optional[UUID] = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await CommitService(db).get_user_commits(user_id, days=days, project_id=project_id)


@router.get("/{user_id}/performance-trend", response_model=List[PerformanceTrendOut])
async def get_user_performance_trend(
    user_id: UUID,
    days: int = Query(90, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await PerformanceScoreService(db).get_user_score_trend(user_id, days=days)
