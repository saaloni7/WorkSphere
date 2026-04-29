"""Project routes."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_admin_or_manager
from app.config.database import get_db
from app.models.enums import ProjectStatus
from app.models.user import User
from app.schemas.project import (
    ProjectCreate,
    ProjectMetricsOut,
    ProjectOut,
    ProjectUpdate,
)
from app.services.project_metrics_service import ProjectMetricsService
from app.services.project_service import ProjectService

router = APIRouter()


@router.get("", response_model=List[ProjectOut])
async def list_projects(
    status_filter: Optional[ProjectStatus] = Query(None, alias="status"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await ProjectService(db).get_projects(
        status=status_filter, limit=limit, offset=offset
    )


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current: User = Depends(require_admin_or_manager),
):
    return await ProjectService(db).create_project(payload, manager_id=current.id)


@router.get("/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await ProjectService(db).get_project_details(project_id)


@router.put("/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_manager),
):
    return await ProjectService(db).update_project(project_id, payload)


@router.get("/{project_id}/metrics", response_model=ProjectMetricsOut)
async def get_project_metrics(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = ProjectMetricsService(db)
    metrics = await service.repo.get_latest(project_id)
    if metrics is None:
        metrics = await service.calculate_project_metrics(project_id)
    return metrics
