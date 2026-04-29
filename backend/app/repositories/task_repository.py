"""Task repository."""
from datetime import date
from typing import List, Optional, Sequence
from uuid import UUID

from sqlalchemy import and_, func, select

from app.models.enums import TaskStatus
from app.models.task import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    model = Task

    async def get_by_project(
        self,
        project_id: UUID,
        status: Optional[TaskStatus] = None,
        assigned_to: Optional[UUID] = None,
        limit: int = 200,
        offset: int = 0,
    ) -> List[Task]:
        stmt = select(Task).where(
            Task.project_id == project_id, Task.is_deleted.is_(False)
        )
        if status is not None:
            stmt = stmt.where(Task.status == status)
        if assigned_to is not None:
            stmt = stmt.where(Task.assigned_to == assigned_to)
        stmt = stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_assignee(self, user_id: UUID) -> Sequence[Task]:
        result = await self.session.execute(
            select(Task).where(
                Task.assigned_to == user_id, Task.is_deleted.is_(False)
            )
        )
        return result.scalars().all()

    async def get_by_status(self, status: TaskStatus) -> Sequence[Task]:
        result = await self.session.execute(
            select(Task).where(Task.status == status, Task.is_deleted.is_(False))
        )
        return result.scalars().all()

    async def get_overdue(self, project_id: Optional[UUID] = None) -> List[Task]:
        today = date.today()
        stmt = select(Task).where(
            Task.due_date < today,
            Task.status != TaskStatus.DONE,
            Task.is_deleted.is_(False),
        )
        if project_id:
            stmt = stmt.where(Task.project_id == project_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_deadline(self, project_id: Optional[UUID] = None) -> List[Task]:
        stmt = select(Task).where(
            Task.is_deleted.is_(False), Task.due_date.is_not(None)
        ).order_by(Task.due_date.asc())
        if project_id:
            stmt = stmt.where(Task.project_id == project_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, task_id: UUID) -> bool:
        task = await self.get_by_id(task_id)
        if not task:
            return False
        task.is_deleted = True
        await self.session.flush()
        return True

    async def count_by_status(self, project_id: UUID) -> dict:
        stmt = (
            select(Task.status, func.count())
            .where(Task.project_id == project_id, Task.is_deleted.is_(False))
            .group_by(Task.status)
        )
        result = await self.session.execute(stmt)
        return {row[0]: row[1] for row in result.all()}

    async def count_completed_for_user(
        self, project_id: UUID, user_id: UUID
    ) -> tuple[int, int]:
        """Returns (completed, on_time)."""
        completed_stmt = select(func.count()).where(
            Task.project_id == project_id,
            Task.assigned_to == user_id,
            Task.status == TaskStatus.DONE,
            Task.is_deleted.is_(False),
        )
        completed_result = await self.session.execute(completed_stmt)
        completed = int(completed_result.scalar_one() or 0)

        on_time_stmt = select(func.count()).where(
            Task.project_id == project_id,
            Task.assigned_to == user_id,
            Task.status == TaskStatus.DONE,
            Task.is_deleted.is_(False),
            and_(Task.completed_date.is_not(None), Task.due_date.is_not(None)),
            Task.completed_date <= Task.due_date,
        )
        on_time_result = await self.session.execute(on_time_stmt)
        on_time = int(on_time_result.scalar_one() or 0)

        return completed, on_time
