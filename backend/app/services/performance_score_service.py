"""Performance scoring."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import PerformanceTrend
from app.models.performance_score import PerformanceScore
from app.models.performance_trend import PerformanceTrendRecord
from app.repositories import (
    CommitRepository,
    PerformanceScoreRepository,
    PerformanceTrendRepository,
    ProjectRepository,
    PullRequestRepository,
    TaskRepository,
    UserRepository,
)
from app.utils.helpers import clamp, safe_div, today


class PerformanceScoreService:
    """Calculate productivity / completion / collaboration / overall scores."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.score_repo = PerformanceScoreRepository(session)
        self.trend_repo = PerformanceTrendRepository(session)
        self.commit_repo = CommitRepository(session)
        self.pr_repo = PullRequestRepository(session)
        self.task_repo = TaskRepository(session)
        self.user_repo = UserRepository(session)
        self.project_repo = ProjectRepository(session)

    async def calculate_overall_score(
        self, user_id: UUID, project_id: UUID, score_date=None
    ) -> PerformanceScore:
        score_date = score_date or today()
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        commit_metrics = await self.commit_repo.aggregate_user_metrics(
            project_id, since=cutoff
        )
        pr_counts = await self.pr_repo.count_by_user(project_id)
        review_counts = await self.pr_repo.reviews_by_user(project_id)

        team_size = max(len(commit_metrics), 1)
        avg_commits = safe_div(
            sum(m["commits"] for m in commit_metrics.values()), team_size
        )
        avg_lines = safe_div(
            sum(m["additions"] + m["deletions"] for m in commit_metrics.values()),
            team_size,
        )
        avg_prs = safe_div(sum(pr_counts.values()), max(len(pr_counts), 1))

        user_metric = commit_metrics.get(user_id, {"commits": 0, "additions": 0, "deletions": 0})
        user_commits = user_metric["commits"]
        user_lines = user_metric["additions"] + user_metric["deletions"]
        user_prs = pr_counts.get(user_id, 0)
        user_reviews = review_counts.get(user_id, 0)

        productivity = self._productivity_score(
            user_commits, user_lines, user_prs, avg_commits, avg_lines, avg_prs
        )

        completed, on_time = await self.task_repo.count_completed_for_user(
            project_id, user_id
        )
        completion = self._completion_score(completed, on_time)

        collaboration = self._collaboration_score(
            user_reviews=user_reviews,
            team_avg_reviews=safe_div(
                sum(review_counts.values()), max(len(review_counts), 1)
            ),
            helpful_comments=0,
            mentoring_sessions=0,
        )

        overall = self._overall(productivity, completion, collaboration)

        data = {
            "user_id": user_id,
            "project_id": project_id,
            "score_date": score_date,
            "commits_count": user_commits,
            "lines_added": user_metric["additions"],
            "lines_deleted": user_metric["deletions"],
            "productivity_score": Decimal(f"{productivity:.2f}"),
            "tasks_completed": completed,
            "tasks_on_time": on_time,
            "tasks_late": max(completed - on_time, 0),
            "completion_efficiency": Decimal(f"{completion:.2f}"),
            "pr_reviews_given": user_reviews,
            "helpful_comments": 0,
            "mentoring_sessions": 0,
            "collaboration_score": Decimal(f"{collaboration:.2f}"),
            "overall_score": Decimal(f"{overall:.2f}"),
        }
        record = await self.score_repo.upsert(data)
        await self._record_trend(user_id, project_id, score_date, overall)
        await self.session.commit()
        return record

    async def calculate_all_scores_daily(self) -> int:
        users = await self.user_repo.list_all_active()
        projects = await self.project_repo.list_all()
        count = 0
        for project in projects:
            for user in users:
                try:
                    await self.calculate_overall_score(user.id, project.id)
                    count += 1
                except Exception as exc:  # pragma: no cover - defensive
                    logger.exception(f"Score calc failed for {user.id}/{project.id}: {exc}")
        return count

    async def get_user_score(
        self, user_id: UUID, project_id: UUID
    ) -> Optional[PerformanceScore]:
        return await self.score_repo.get_latest(user_id, project_id)

    async def get_user_score_trend(
        self, user_id: UUID, days: int = 90
    ) -> List[PerformanceTrendRecord]:
        return await self.trend_repo.get_user_trend(user_id, days=days)

    async def get_project_team_scores(
        self, project_id: UUID
    ) -> List[PerformanceScore]:
        return await self.score_repo.get_latest_per_user(project_id)

    async def weekly_comparison(self, project_id: UUID) -> List[Dict]:
        current_scores = await self.score_repo.get_latest_per_user(project_id)
        results: List[Dict] = []
        last_week = today() - timedelta(days=7)
        for score in current_scores:
            history = await self.score_repo.get_by_date_range(
                score.user_id, last_week - timedelta(days=7), last_week
            )
            previous = history[-1].overall_score if history else Decimal("0")
            change = float(score.overall_score) - float(previous)
            results.append(
                {
                    "user_id": score.user_id,
                    "current_week_score": score.overall_score,
                    "previous_week_score": previous,
                    "change_points": Decimal(f"{change:.2f}"),
                    "trend": self._trend_label(change),
                }
            )
        return results

    async def _record_trend(
        self, user_id: UUID, project_id: UUID, score_date, current_score: float
    ) -> None:
        scores = await self.score_repo.get_by_date_range(
            user_id, score_date - timedelta(days=14), score_date - timedelta(days=1)
        )
        previous = float(scores[-1].overall_score) if scores else 0.0
        change = current_score - previous
        record = PerformanceTrendRecord(
            user_id=user_id,
            project_id=project_id,
            score_date=score_date,
            previous_score=Decimal(f"{previous:.2f}"),
            current_score=Decimal(f"{current_score:.2f}"),
            change_points=Decimal(f"{change:.2f}"),
            trend=self._trend_label(change),
        )
        self.session.add(record)
        await self.session.flush()

    @staticmethod
    def _productivity_score(
        user_commits: int,
        user_lines: int,
        user_prs: int,
        avg_commits: float,
        avg_lines: float,
        avg_prs: float,
    ) -> float:
        commits_ratio = safe_div(user_commits, avg_commits)
        lines_ratio = safe_div(user_lines, avg_lines)
        prs_ratio = safe_div(user_prs, avg_prs)
        score = (commits_ratio * 0.4 + lines_ratio * 0.35 + prs_ratio * 0.25) * 100
        return clamp(score)

    @staticmethod
    def _completion_score(
        tasks_completed: int, tasks_on_time: int, rework_count: int = 0
    ) -> float:
        if tasks_completed == 0:
            return 0.0
        completion_rate = 1.0
        on_time_rate = safe_div(tasks_on_time, tasks_completed)
        quality_factor = max(0.0, 1.0 - safe_div(rework_count, tasks_completed))
        score = (completion_rate * 0.4 + on_time_rate * 0.4 + quality_factor * 0.2) * 100
        return clamp(score)

    @staticmethod
    def _collaboration_score(
        user_reviews: int,
        team_avg_reviews: float,
        helpful_comments: int,
        mentoring_sessions: int,
    ) -> float:
        reviews_ratio = safe_div(user_reviews, max(team_avg_reviews, 1))
        comments_ratio = safe_div(helpful_comments, max(team_avg_reviews, 1))
        help_factor = min(1.0, safe_div(mentoring_sessions, 5))
        score = (reviews_ratio * 0.5 + comments_ratio * 0.3 + help_factor * 0.2) * 100
        return clamp(score)

    @staticmethod
    def _overall(productivity: float, completion: float, collaboration: float) -> float:
        return clamp(
            productivity * 0.4 + completion * 0.3 + collaboration * 0.3
        )

    @staticmethod
    def _trend_label(change: float) -> PerformanceTrend:
        if change > 1:
            return PerformanceTrend.IMPROVING
        if change < -1:
            return PerformanceTrend.DECLINING
        return PerformanceTrend.STABLE
