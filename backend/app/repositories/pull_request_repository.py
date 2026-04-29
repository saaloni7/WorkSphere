"""Pull request repository."""
from typing import Dict, List, Optional, Sequence
from uuid import UUID

from sqlalchemy import func, select

from app.models.enums import PRStatus
from app.models.pull_request import PullRequest
from app.repositories.base import BaseRepository


class PullRequestRepository(BaseRepository[PullRequest]):
    model = PullRequest

    async def get_by_user(self, user_id: UUID) -> Sequence[PullRequest]:
        result = await self.session.execute(
            select(PullRequest).where(PullRequest.user_id == user_id)
        )
        return result.scalars().all()

    async def get_by_project(
        self, project_id: UUID, status: Optional[PRStatus] = None
    ) -> List[PullRequest]:
        stmt = select(PullRequest).where(PullRequest.project_id == project_id)
        if status is not None:
            stmt = stmt.where(PullRequest.status == status)
        stmt = stmt.order_by(PullRequest.created_date.desc().nullslast())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_status(self, status: PRStatus) -> Sequence[PullRequest]:
        result = await self.session.execute(
            select(PullRequest).where(PullRequest.status == status)
        )
        return result.scalars().all()

    async def get_by_project_number(
        self, project_id: UUID, pr_number: int
    ) -> Optional[PullRequest]:
        result = await self.session.execute(
            select(PullRequest).where(
                PullRequest.project_id == project_id,
                PullRequest.pr_number == pr_number,
            )
        )
        return result.scalar_one_or_none()

    async def count_by_user(self, project_id: UUID) -> Dict[UUID, int]:
        stmt = (
            select(PullRequest.user_id, func.count())
            .where(PullRequest.project_id == project_id, PullRequest.user_id.is_not(None))
            .group_by(PullRequest.user_id)
        )
        result = await self.session.execute(stmt)
        return {row[0]: int(row[1]) for row in result.all()}

    async def reviews_by_user(self, project_id: UUID) -> Dict[UUID, int]:
        stmt = (
            select(PullRequest.user_id, func.coalesce(func.sum(PullRequest.review_count), 0))
            .where(PullRequest.project_id == project_id, PullRequest.user_id.is_not(None))
            .group_by(PullRequest.user_id)
        )
        result = await self.session.execute(stmt)
        return {row[0]: int(row[1] or 0) for row in result.all()}

    async def total_for_project(self, project_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count()).where(PullRequest.project_id == project_id)
        )
        return int(result.scalar_one() or 0)

    async def merged_for_project(self, project_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count()).where(
                PullRequest.project_id == project_id,
                PullRequest.status == PRStatus.MERGED,
            )
        )
        return int(result.scalar_one() or 0)
