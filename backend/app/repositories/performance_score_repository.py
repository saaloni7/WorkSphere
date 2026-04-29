"""Performance score and trend repositories."""
from datetime import date, timedelta
from typing import List, Optional, Sequence
from uuid import UUID

from sqlalchemy import desc, select

from app.models.performance_score import PerformanceScore
from app.models.performance_trend import PerformanceTrendRecord
from app.repositories.base import BaseRepository


class PerformanceScoreRepository(BaseRepository[PerformanceScore]):
    model = PerformanceScore

    async def get_latest(
        self, user_id: UUID, project_id: UUID
    ) -> Optional[PerformanceScore]:
        result = await self.session.execute(
            select(PerformanceScore)
            .where(
                PerformanceScore.user_id == user_id,
                PerformanceScore.project_id == project_id,
            )
            .order_by(desc(PerformanceScore.score_date))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_date(
        self, user_id: UUID, project_id: UUID, score_date: date
    ) -> Optional[PerformanceScore]:
        result = await self.session.execute(
            select(PerformanceScore).where(
                PerformanceScore.user_id == user_id,
                PerformanceScore.project_id == project_id,
                PerformanceScore.score_date == score_date,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_date_range(
        self, user_id: UUID, start_date: date, end_date: date
    ) -> List[PerformanceScore]:
        result = await self.session.execute(
            select(PerformanceScore)
            .where(
                PerformanceScore.user_id == user_id,
                PerformanceScore.score_date >= start_date,
                PerformanceScore.score_date <= end_date,
            )
            .order_by(PerformanceScore.score_date.asc())
        )
        return list(result.scalars().all())

    async def get_all_scores(
        self, project_id: UUID, score_date: date
    ) -> Sequence[PerformanceScore]:
        result = await self.session.execute(
            select(PerformanceScore).where(
                PerformanceScore.project_id == project_id,
                PerformanceScore.score_date == score_date,
            )
        )
        return result.scalars().all()

    async def get_latest_per_user(
        self, project_id: UUID
    ) -> List[PerformanceScore]:
        """Latest score per user in project — uses DISTINCT ON for Postgres."""
        from sqlalchemy import text

        stmt = text(
            """
            SELECT DISTINCT ON (user_id) *
            FROM performance_scores
            WHERE project_id = :project_id
            ORDER BY user_id, score_date DESC
            """
        )
        result = await self.session.execute(stmt, {"project_id": project_id})
        rows = result.fetchall()
        scores: List[PerformanceScore] = []
        for row in rows:
            mapping = row._mapping
            scores.append(
                PerformanceScore(
                    id=mapping["id"],
                    user_id=mapping["user_id"],
                    project_id=mapping["project_id"],
                    score_date=mapping["score_date"],
                    commits_count=mapping["commits_count"],
                    lines_added=mapping["lines_added"],
                    lines_deleted=mapping["lines_deleted"],
                    productivity_score=mapping["productivity_score"],
                    tasks_completed=mapping["tasks_completed"],
                    tasks_on_time=mapping["tasks_on_time"],
                    tasks_late=mapping["tasks_late"],
                    completion_efficiency=mapping["completion_efficiency"],
                    pr_reviews_given=mapping["pr_reviews_given"],
                    helpful_comments=mapping["helpful_comments"],
                    mentoring_sessions=mapping["mentoring_sessions"],
                    collaboration_score=mapping["collaboration_score"],
                    overall_score=mapping["overall_score"],
                )
            )
        return scores

    async def upsert(self, data: dict) -> PerformanceScore:
        existing = await self.get_by_date(
            data["user_id"], data["project_id"], data["score_date"]
        )
        if existing:
            for key, value in data.items():
                setattr(existing, key, value)
            await self.session.flush()
            await self.session.refresh(existing)
            return existing
        return await self.create(data)


class PerformanceTrendRepository(BaseRepository[PerformanceTrendRecord]):
    model = PerformanceTrendRecord

    async def get_user_trend(
        self, user_id: UUID, days: int = 90
    ) -> List[PerformanceTrendRecord]:
        cutoff = date.today() - timedelta(days=days)
        result = await self.session.execute(
            select(PerformanceTrendRecord)
            .where(
                PerformanceTrendRecord.user_id == user_id,
                PerformanceTrendRecord.score_date >= cutoff,
            )
            .order_by(PerformanceTrendRecord.score_date.asc())
        )
        return list(result.scalars().all())

    async def get_latest(
        self, user_id: UUID, project_id: UUID
    ) -> Optional[PerformanceTrendRecord]:
        result = await self.session.execute(
            select(PerformanceTrendRecord)
            .where(
                PerformanceTrendRecord.user_id == user_id,
                PerformanceTrendRecord.project_id == project_id,
            )
            .order_by(desc(PerformanceTrendRecord.score_date))
            .limit(1)
        )
        return result.scalar_one_or_none()
