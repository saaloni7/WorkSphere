"""Project metrics aggregation."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Dict, List
from uuid import UUID

from loguru import logger
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ResourceNotFoundError
from app.models.commit import Commit
from app.models.enums import (
    PRStatus,
    ProjectStatus,
    TaskStatus,
)
from app.models.project_metrics import ProjectMetrics
from app.models.task import Task
from app.repositories import (
    CommitRepository,
    PerformanceScoreRepository,
    ProjectMetricsRepository,
    ProjectRepository,
    PullRequestRepository,
    TaskRepository,
    UserRepository,
)
from app.schemas.dashboard import (
    CommitsTimePoint,
    DashboardResponse,
    GitActivity,
    MetricChange,
    ProjectProgressPoint,
    TaskDeadlinePoint,
    TaskOverview,
    TaskStatusPoint,
    TopContributor,
)
from app.schemas.performance import TeamPerformanceItem
from app.services.project_service import ProjectService
from app.utils.helpers import (
    clamp,
    progress_status,
    safe_div,
    status_label,
    today,
)


class ProjectMetricsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ProjectMetricsRepository(session)
        self.project_repo = ProjectRepository(session)
        self.task_repo = TaskRepository(session)
        self.commit_repo = CommitRepository(session)
        self.pr_repo = PullRequestRepository(session)
        self.user_repo = UserRepository(session)
        self.score_repo = PerformanceScoreRepository(session)

    async def calculate_project_metrics(
        self, project_id: UUID, metric_date: date | None = None
    ) -> ProjectMetrics:
        metric_date = metric_date or today()
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise ResourceNotFoundError("Project not found")

        tasks = await self.task_repo.get_by_project(project_id, limit=10_000)
        total_tasks = len(tasks)
        tasks_to_do = sum(1 for t in tasks if t.status == TaskStatus.TO_DO)
        tasks_in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
        tasks_done = sum(1 for t in tasks if t.status == TaskStatus.DONE)
        tasks_overdue = sum(
            1
            for t in tasks
            if t.status != TaskStatus.DONE
            and t.due_date is not None
            and t.due_date < metric_date
        )

        completion = clamp(safe_div(tasks_done, total_tasks) * 100)
        on_time = await ProjectService(self.session).calculate_on_time_percentage(project_id)

        total_commits = await self.commit_repo.total_for_project(project_id)
        total_prs = await self.pr_repo.total_for_project(project_id)
        merged_prs = await self.pr_repo.merged_for_project(project_id)

        branch_query = (
            select(func.count(func.distinct(Commit.branch_name)))
            .where(Commit.project_id == project_id, Commit.branch_name.is_not(None))
        )
        branches_count = int((await self.session.execute(branch_query)).scalar_one() or 0)

        active_query = (
            select(func.count(func.distinct(Commit.user_id)))
            .where(
                Commit.project_id == project_id,
                Commit.commit_date >= datetime.now(timezone.utc) - timedelta(days=14),
            )
        )
        team_active = int((await self.session.execute(active_query)).scalar_one() or 0)

        latest_scores = await self.score_repo.get_latest_per_user(project_id)
        avg_productivity = (
            clamp(
                safe_div(
                    float(sum(s.productivity_score for s in latest_scores)),
                    len(latest_scores),
                )
            )
            if latest_scores
            else 0.0
        )

        progress = await ProjectService(self.session).calculate_project_progress(project_id)
        planned_progress = progress["planned_progress"]
        actual_progress = progress["actual_progress"]
        days_remaining = progress["days_remaining"]

        data = {
            "project_id": project_id,
            "metric_date": metric_date,
            "total_tasks": total_tasks,
            "tasks_to_do": tasks_to_do,
            "tasks_in_progress": tasks_in_progress,
            "tasks_done": tasks_done,
            "tasks_overdue": tasks_overdue,
            "completion_percentage": Decimal(f"{completion:.2f}"),
            "on_time_percentage": Decimal(f"{on_time:.2f}"),
            "total_commits": total_commits,
            "total_prs": total_prs,
            "merged_prs": merged_prs,
            "branches_count": branches_count,
            "team_members_active": team_active,
            "avg_productivity_score": Decimal(f"{avg_productivity:.2f}"),
            "planned_progress": Decimal(f"{planned_progress:.2f}"),
            "actual_progress": Decimal(f"{actual_progress:.2f}"),
            "planned_completion_date": project.planned_completion or project.end_date,
            "days_remaining": days_remaining,
        }
        record = await self.repo.upsert(data)
        await self.session.commit()
        return record

    async def snapshot_all_projects(self) -> int:
        projects = await self.project_repo.list_all()
        count = 0
        for project in projects:
            try:
                await self.calculate_project_metrics(project.id)
                count += 1
            except Exception as exc:  # pragma: no cover
                logger.exception(f"Metrics snapshot failed for {project.id}: {exc}")
        return count

    async def get_dashboard_data(self, project_id: UUID) -> DashboardResponse:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise ResourceNotFoundError("Project not found")

        today_metric = await self.repo.get_by_date(project_id, today())
        if not today_metric:
            today_metric = await self.calculate_project_metrics(project_id)

        yesterday = today() - timedelta(days=1)
        previous_metric = await self.repo.get_by_date(project_id, yesterday)

        team_perf = await self._team_performance(project_id)
        history = await self.repo.get_by_date_range(
            project_id, today() - timedelta(days=14), today()
        )
        progress_chart = [
            ProjectProgressPoint(
                date=m.metric_date,
                planned=float(m.planned_progress),
                actual=float(m.actual_progress),
            )
            for m in history
        ]
        if not progress_chart:
            progress_chart = [
                ProjectProgressPoint(
                    date=today_metric.metric_date,
                    planned=float(today_metric.planned_progress),
                    actual=float(today_metric.actual_progress),
                )
            ]

        per_status = await self.task_repo.count_by_status(project_id)
        task_status_chart = [
            TaskStatusPoint(status=k.value if hasattr(k, "value") else str(k), count=v)
            for k, v in per_status.items()
        ]

        commits_per_day = await self.commit_repo.commits_per_day(project_id, days=7)
        commits_chart = [
            CommitsTimePoint(date=d, commits=c) for d, c in commits_per_day
        ]

        contributors_raw = await self.commit_repo.top_contributors(project_id, limit=5)
        users = {
            u.id: u
            for u in await self.user_repo.get_active_users(
                [c[0] for c in contributors_raw]
            )
        }
        top_contributors = [
            TopContributor(
                user_id=row[0],
                full_name=users[row[0]].full_name if row[0] in users else "Unknown",
                avatar_url=users[row[0]].avatar_url if row[0] in users else None,
                commits=row[1],
                additions=row[2],
                deletions=row[3],
            )
            for row in contributors_raw
            if row[0] in users
        ]

        deadline_chart = await self._task_deadline_distribution(project_id)

        def _change(curr: float, prev: float) -> float:
            if prev == 0:
                return 0.0
            return round(((curr - prev) / prev) * 100, 2)

        return DashboardResponse(
            project_id=project.id,
            project_name=project.name,
            project_status=project.status.value,
            project_progress=today_metric.actual_progress,
            tasks_completed=MetricChange(
                value=today_metric.tasks_done,
                total=today_metric.total_tasks,
                change_percent=_change(
                    today_metric.tasks_done,
                    previous_metric.tasks_done if previous_metric else 0,
                ),
            ),
            on_time_tasks=MetricChange(
                percentage=float(today_metric.on_time_percentage),
                change_percent=float(today_metric.on_time_percentage)
                - float(previous_metric.on_time_percentage if previous_metric else 0),
            ),
            overdue_tasks=MetricChange(
                count=today_metric.tasks_overdue,
                change=today_metric.tasks_overdue
                - (previous_metric.tasks_overdue if previous_metric else 0),
            ),
            active_members=MetricChange(
                count=today_metric.team_members_active,
                total=len(team_perf),
                change=today_metric.team_members_active
                - (previous_metric.team_members_active if previous_metric else 0),
            ),
            avg_productivity_score=MetricChange(
                score=float(today_metric.avg_productivity_score),
                change=float(today_metric.avg_productivity_score)
                - float(
                    previous_metric.avg_productivity_score if previous_metric else 0
                ),
            ),
            team_performance=team_perf,
            task_overview=TaskOverview(
                to_do=today_metric.tasks_to_do,
                in_progress=today_metric.tasks_in_progress,
                done=today_metric.tasks_done,
                overdue=today_metric.tasks_overdue,
            ),
            git_activity=GitActivity(
                commits=today_metric.total_commits,
                prs=today_metric.total_prs,
                merged=today_metric.merged_prs,
                branches=today_metric.branches_count,
            ),
            project_progress_chart=progress_chart,
            task_status_chart=task_status_chart,
            task_deadline_chart=deadline_chart,
            commits_over_time=commits_chart,
            top_contributors=top_contributors,
        )

    async def get_team_performance(
        self, project_id: UUID
    ) -> List[TeamPerformanceItem]:
        return await self._team_performance(project_id)

    async def _team_performance(
        self, project_id: UUID
    ) -> List[TeamPerformanceItem]:
        scores = await self.score_repo.get_latest_per_user(project_id)
        scores.sort(key=lambda s: s.overall_score, reverse=True)
        if not scores:
            return []
        users = {
            u.id: u
            for u in await self.user_repo.get_active_users(
                [s.user_id for s in scores]
            )
        }
        from app.repositories import PerformanceTrendRepository

        trend_repo = PerformanceTrendRepository(self.session)
        items: List[TeamPerformanceItem] = []
        for score in scores:
            user = users.get(score.user_id)
            if not user:
                continue
            trend = await trend_repo.get_latest(score.user_id, project_id)
            from app.models.enums import PerformanceTrend as TrendEnum

            items.append(
                TeamPerformanceItem(
                    user_id=user.id,
                    full_name=user.full_name,
                    email=user.email,
                    avatar_url=user.avatar_url,
                    role=user.role.value,
                    overall_score=score.overall_score,
                    productivity_score=score.productivity_score,
                    completion_efficiency=score.completion_efficiency,
                    collaboration_score=score.collaboration_score,
                    status_label=status_label(float(score.overall_score)),
                    trend=trend.trend if trend else TrendEnum.STABLE,
                    change_points=trend.change_points if trend else Decimal("0"),
                )
            )
        return items

    async def _task_deadline_distribution(
        self, project_id: UUID
    ) -> List[TaskDeadlinePoint]:
        tasks = await self.task_repo.get_by_project(project_id, limit=10_000)
        buckets = {"Overdue": 0, "Due this week": 0, "Due later": 0, "No due date": 0}
        current = today()
        week_end = current + timedelta(days=7)
        for t in tasks:
            if t.status == TaskStatus.DONE:
                continue
            if t.due_date is None:
                buckets["No due date"] += 1
            elif t.due_date < current:
                buckets["Overdue"] += 1
            elif t.due_date <= week_end:
                buckets["Due this week"] += 1
            else:
                buckets["Due later"] += 1
        return [TaskDeadlinePoint(label=k, count=v) for k, v in buckets.items()]
