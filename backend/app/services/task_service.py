"""Task business logic."""
from datetime import date
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ResourceNotFoundError, ValidationError
from app.models.enums import TaskStatus
from app.models.task import Task
from app.repositories import (
    ProjectRepository,
    TaskRepository,
    UserRepository,
)
from app.schemas.task import TaskCreate, TaskUpdate
from app.utils.helpers import today


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = TaskRepository(session)
        self.user_repo = UserRepository(session)
        self.project_repo = ProjectRepository(session)

    async def create_task(self, payload: TaskCreate, created_by: UUID) -> Task:
        await self._ensure_project_exists(payload.project_id)
        if payload.due_date and payload.due_date < today():
            raise ValidationError("due_date cannot be in the past")
        if payload.assigned_to and not await self.user_repo.get_by_id(payload.assigned_to):
            raise ValidationError("assigned_to user does not exist")
        data = payload.model_dump()
        data["created_by"] = created_by
        task = await self.repo.create(data)
        await self.session.commit()
        return task

    async def get_tasks(
        self,
        project_id: Optional[UUID] = None,
        status: Optional[TaskStatus] = None,
        assigned_to: Optional[UUID] = None,
        limit: int = 200,
        offset: int = 0,
    ) -> List[Task]:
        if project_id:
            return await self.repo.get_by_project(
                project_id=project_id,
                status=status,
                assigned_to=assigned_to,
                limit=limit,
                offset=offset,
            )
        filters = {}
        if status:
            filters["status"] = status
        if assigned_to:
            filters["assigned_to"] = assigned_to
        tasks = await self.repo.get_all(filters=filters, limit=limit, offset=offset)
        return [t for t in tasks if not t.is_deleted]

    async def get_task(self, task_id: UUID) -> Task:
        task = await self.repo.get_by_id(task_id)
        if not task or task.is_deleted:
            raise ResourceNotFoundError("Task not found")
        return task

    async def update_task(self, task_id: UUID, payload: TaskUpdate) -> Task:
        task = await self.get_task(task_id)
        data = payload.model_dump(exclude_none=True)
        if "assigned_to" in data and data["assigned_to"]:
            if not await self.user_repo.get_by_id(data["assigned_to"]):
                raise ValidationError("assigned_to user does not exist")
        for key, value in data.items():
            setattr(task, key, value)
        if data.get("status") == TaskStatus.DONE and not task.completed_date:
            task.completed_date = today()
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def update_task_status(self, task_id: UUID, status: TaskStatus) -> Task:
        task = await self.get_task(task_id)
        task.status = status
        if status == TaskStatus.DONE and not task.completed_date:
            task.completed_date = today()
        if status != TaskStatus.DONE:
            task.completed_date = None
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete_task(self, task_id: UUID) -> None:
        success = await self.repo.soft_delete(task_id)
        if not success:
            raise ResourceNotFoundError("Task not found")
        await self.session.commit()

    async def get_overdue_tasks(self, project_id: Optional[UUID] = None) -> List[Task]:
        return await self.repo.get_overdue(project_id)

    async def get_tasks_by_deadline(
        self, project_id: Optional[UUID] = None
    ) -> List[Task]:
        return await self.repo.get_by_deadline(project_id)

    async def _ensure_project_exists(self, project_id: UUID) -> None:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise ResourceNotFoundError("Project not found")
