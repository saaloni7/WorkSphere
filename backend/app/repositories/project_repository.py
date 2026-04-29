"""Project repository."""
from typing import List, Optional, Sequence
from uuid import UUID

from sqlalchemy import select

from app.models.enums import ProjectStatus
from app.models.project import Project
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    model = Project

    async def get_by_manager(self, manager_id: UUID) -> Sequence[Project]:
        result = await self.session.execute(
            select(Project).where(Project.manager_id == manager_id)
        )
        return result.scalars().all()

    async def get_by_status(
        self, status: ProjectStatus, limit: int = 100, offset: int = 0
    ) -> Sequence[Project]:
        result = await self.session.execute(
            select(Project).where(Project.status == status).limit(limit).offset(offset)
        )
        return result.scalars().all()

    async def list_paginated(
        self,
        status: Optional[ProjectStatus] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Project]:
        stmt = select(Project)
        if status is not None:
            stmt = stmt.where(Project.status == status)
        stmt = stmt.order_by(Project.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_all(self) -> List[Project]:
        result = await self.session.execute(select(Project))
        return list(result.scalars().all())
