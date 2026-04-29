"""Dashboard aggregated response schemas."""
from datetime import date
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from app.schemas.performance import TeamPerformanceItem


class MetricChange(BaseModel):
    value: Optional[float] = None
    total: Optional[int] = None
    count: Optional[int] = None
    percentage: Optional[float] = None
    score: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None


class TaskOverview(BaseModel):
    to_do: int
    in_progress: int
    done: int
    overdue: int


class GitActivity(BaseModel):
    commits: int
    prs: int
    merged: int
    branches: int


class ProjectProgressPoint(BaseModel):
    date: date
    planned: float
    actual: float


class TaskStatusPoint(BaseModel):
    status: str
    count: int


class TaskDeadlinePoint(BaseModel):
    label: str
    count: int


class CommitsTimePoint(BaseModel):
    date: date
    commits: int


class TopContributor(BaseModel):
    user_id: UUID
    full_name: str
    avatar_url: Optional[str] = None
    commits: int
    additions: int
    deletions: int


class DashboardResponse(BaseModel):
    project_id: UUID
    project_name: str
    project_status: str
    project_progress: Decimal

    tasks_completed: MetricChange
    on_time_tasks: MetricChange
    overdue_tasks: MetricChange
    active_members: MetricChange
    avg_productivity_score: MetricChange

    team_performance: List[TeamPerformanceItem]
    task_overview: TaskOverview
    git_activity: GitActivity

    project_progress_chart: List[ProjectProgressPoint]
    task_status_chart: List[TaskStatusPoint]
    task_deadline_chart: List[TaskDeadlinePoint]
    commits_over_time: List[CommitsTimePoint]
    top_contributors: List[TopContributor]
