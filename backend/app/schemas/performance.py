"""Performance schemas."""
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import PerformanceTrend


class PerformanceScoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    project_id: UUID
    score_date: date

    commits_count: int
    lines_added: int
    lines_deleted: int
    productivity_score: Decimal

    tasks_completed: int
    tasks_on_time: int
    tasks_late: int
    completion_efficiency: Decimal

    pr_reviews_given: int
    helpful_comments: int
    mentoring_sessions: int
    collaboration_score: Decimal

    overall_score: Decimal


class PerformanceTrendOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    project_id: UUID
    score_date: date
    previous_score: Decimal
    current_score: Decimal
    change_points: Decimal
    trend: PerformanceTrend


class TeamPerformanceItem(BaseModel):
    user_id: UUID
    full_name: str
    email: str
    avatar_url: Optional[str] = None
    role: str
    overall_score: Decimal
    productivity_score: Decimal
    completion_efficiency: Decimal
    collaboration_score: Decimal
    status_label: str
    trend: PerformanceTrend
    change_points: Decimal


class WeeklyPerformanceComparison(BaseModel):
    user_id: UUID
    full_name: str
    current_week_score: Decimal
    previous_week_score: Decimal
    change_points: Decimal
    trend: PerformanceTrend
