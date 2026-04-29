"""Project metrics repository."""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy import desc, select

from app.models.project_metrics import ProjectMetrics
from app.repositories.base import BaseRepository


class ProjectMetricsRepository(BaseRepository[ProjectMetrics]):
    model = ProjectMetrics

    async def get_latest(self, project_id: UUID) -> Optional[ProjectMetrics]:
        result = await self.session.execute(
            select(ProjectMetrics)
            .where(ProjectMetrics.project_id == project_id)
            .order_by(desc(ProjectMetrics.metric_date))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_date(
        self, project_id: UUID, metric_date: date
    ) -> Optional[ProjectMetrics]:
        result = await self.session.execute(
            select(ProjectMetrics).where(
                ProjectMetrics.project_id == project_id,
                ProjectMetrics.metric_date == metric_date,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_date_range(
        self, project_id: UUID, start_date: date, end_date: date
    ) -> List[ProjectMetrics]:
        result = await self.session.execute(
            select(ProjectMetrics)
            .where(
                ProjectMetrics.project_id == project_id,
                ProjectMetrics.metric_date >= start_date,
                ProjectMetrics.metric_date <= end_date,
            )
            .order_by(ProjectMetrics.metric_date.asc())
        )
        return list(result.scalars().all())

    async def upsert(self, data: dict) -> ProjectMetrics:
        existing = await self.get_by_date(data["project_id"], data["metric_date"])
        if existing:
            for key, value in data.items():
                setattr(existing, key, value)
            await self.session.flush()
            await self.session.refresh(existing)
            return existing
        return await self.create(data)
