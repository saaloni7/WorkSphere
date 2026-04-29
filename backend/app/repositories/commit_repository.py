"""Commit repository."""
from datetime import date, datetime, timedelta, timezone
from typing import Dict, List, Optional, Sequence
from uuid import UUID

from sqlalchemy import desc, func, select

from app.models.commit import Commit
from app.repositories.base import BaseRepository


class CommitRepository(BaseRepository[Commit]):
    model = Commit

    async def get_by_user(
        self,
        user_id: UUID,
        days: Optional[int] = None,
        project_id: Optional[UUID] = None,
    ) -> List[Commit]:
        stmt = select(Commit).where(Commit.user_id == user_id)
        if project_id:
            stmt = stmt.where(Commit.project_id == project_id)
        if days is not None:
            since = datetime.now(timezone.utc) - timedelta(days=days)
            stmt = stmt.where(Commit.commit_date >= since)
        stmt = stmt.order_by(desc(Commit.commit_date))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_project(self, project_id: UUID) -> Sequence[Commit]:
        result = await self.session.execute(
            select(Commit).where(Commit.project_id == project_id)
        )
        return result.scalars().all()

    async def get_after_date(
        self, project_id: UUID, after: datetime
    ) -> List[Commit]:
        result = await self.session.execute(
            select(Commit)
            .where(Commit.project_id == project_id, Commit.commit_date >= after)
            .order_by(Commit.commit_date.desc())
        )
        return list(result.scalars().all())

    async def get_by_hash(self, commit_hash: str) -> Optional[Commit]:
        result = await self.session.execute(
            select(Commit).where(Commit.commit_hash == commit_hash)
        )
        return result.scalar_one_or_none()

    async def count_by_user(self, project_id: UUID) -> Dict[UUID, int]:
        stmt = (
            select(Commit.user_id, func.count())
            .where(Commit.project_id == project_id, Commit.user_id.is_not(None))
            .group_by(Commit.user_id)
        )
        result = await self.session.execute(stmt)
        return {row[0]: int(row[1]) for row in result.all()}

    async def aggregate_user_metrics(
        self, project_id: UUID, since: Optional[datetime] = None
    ) -> Dict[UUID, dict]:
        stmt = (
            select(
                Commit.user_id,
                func.count(),
                func.coalesce(func.sum(Commit.additions), 0),
                func.coalesce(func.sum(Commit.deletions), 0),
            )
            .where(Commit.project_id == project_id, Commit.user_id.is_not(None))
            .group_by(Commit.user_id)
        )
        if since is not None:
            stmt = stmt.where(Commit.commit_date >= since)
        result = await self.session.execute(stmt)
        return {
            row[0]: {
                "commits": int(row[1] or 0),
                "additions": int(row[2] or 0),
                "deletions": int(row[3] or 0),
            }
            for row in result.all()
        }

    async def commits_per_day(
        self, project_id: UUID, days: int = 7
    ) -> List[tuple[date, int]]:
        since = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(
                func.date(Commit.commit_date).label("commit_day"),
                func.count(),
            )
            .where(Commit.project_id == project_id, Commit.commit_date >= since)
            .group_by("commit_day")
            .order_by("commit_day")
        )
        result = await self.session.execute(stmt)
        return [(row[0], int(row[1])) for row in result.all()]

    async def top_contributors(
        self, project_id: UUID, limit: int = 5
    ) -> List[tuple[UUID, int, int, int]]:
        stmt = (
            select(
                Commit.user_id,
                func.count().label("commits"),
                func.coalesce(func.sum(Commit.additions), 0),
                func.coalesce(func.sum(Commit.deletions), 0),
            )
            .where(Commit.project_id == project_id, Commit.user_id.is_not(None))
            .group_by(Commit.user_id)
            .order_by(desc("commits"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [
            (row[0], int(row[1]), int(row[2] or 0), int(row[3] or 0))
            for row in result.all()
        ]

    async def total_for_project(self, project_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count()).where(Commit.project_id == project_id)
        )
        return int(result.scalar_one() or 0)
