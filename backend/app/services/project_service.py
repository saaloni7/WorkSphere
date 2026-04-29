"""Project business logic."""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ResourceNotFoundError, ValidationError
from app.models.enums import ProjectStatus, TaskStatus
from app.models.project import Project
from app.models.task import Task
from app.repositories import ProjectRepository, TaskRepository
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.utils.helpers import clamp, safe_div, today


class ProjectService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ProjectRepository(session)
        self.task_repo = TaskRepository(session)

    async def create_project(
        self, payload: ProjectCreate, manager_id: Optional[UUID] = None
    ) -> Project:
        if (
            payload.start_date
            and payload.end_date
            and payload.end_date < payload.start_date
        ):
            raise ValidationError("end_date must be on or after start_date")
        data = payload.model_dump()
        if manager_id and not data.get("manager_id"):
            data["manager_id"] = manager_id
        project = await self.repo.create(data)
        await self.session.commit()
        return project

    async def get_projects(
        self,
        status: Optional[ProjectStatus] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Project]:
        return await self.repo.list_paginated(status=status, limit=limit, offset=offset)

    async def get_project_details(self, project_id: UUID) -> Project:
        project = await self.repo.get_by_id(project_id)
        if not project:
            raise ResourceNotFoundError("Project not found")
        return project

    async def update_project(
        self, project_id: UUID, payload: ProjectUpdate
    ) -> Project:
        project = await self.get_project_details(project_id)
        data = payload.model_dump(exclude_none=True)
        if "end_date" in data or "start_date" in data:
            start = data.get("start_date", project.start_date)
            end = data.get("end_date", project.end_date)
            if start and end and end < start:
                raise ValidationError("end_date must be on or after start_date")
        for key, value in data.items():
            setattr(project, key, value)
        await self.session.commit()
        await self.session.refresh(project)
        return project

    async def calculate_project_progress(self, project_id: UUID) -> dict:
        """Compute planned/actual progress and days_remaining."""
        project = await self.get_project_details(project_id)
        current = today()

        if project.start_date and project.end_date:
            total = (project.end_date - project.start_date).days
            elapsed = (current - project.start_date).days
            planned = clamp(safe_div(elapsed, total) * 100)
            days_remaining = max(0, (project.end_date - current).days)
        else:
            planned = 0.0
            days_remaining = 0

        tasks = await self.task_repo.get_by_project(project_id, limit=10_000)
        total_tasks = len(tasks)
        completed = sum(1 for t in tasks if t.status == TaskStatus.DONE)
        actual = clamp(safe_div(completed, total_tasks) * 100)

        return {
            "planned_progress": round(planned, 2),
            "actual_progress": round(actual, 2),
            "days_remaining": days_remaining,
            "total_tasks": total_tasks,
            "completed_tasks": completed,
        }

    async def calculate_on_time_percentage(self, project_id: UUID) -> float:
        tasks = await self.task_repo.get_by_project(project_id, limit=10_000)
        done = [t for t in tasks if t.status == TaskStatus.DONE]
        if not done:
            return 0.0
        on_time = sum(
            1
            for t in done
            if t.completed_date and t.due_date and t.completed_date <= t.due_date
        )
        return round(safe_div(on_time, len(done)) * 100, 2)
