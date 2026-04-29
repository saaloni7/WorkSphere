"""Project schemas."""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import ProjectStatus


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: ProjectStatus = ProjectStatus.PLANNING
    planned_completion: Optional[date] = None
    actual_completion: Optional[date] = None
    repository_url: Optional[str] = None


class ProjectCreate(ProjectBase):
    manager_id: Optional[UUID] = None

    @model_validator(mode="after")
    def _validate_dates(self) -> "ProjectCreate":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    manager_id: Optional[UUID] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[ProjectStatus] = None
    planned_completion: Optional[date] = None
    actual_completion: Optional[date] = None
    repository_url: Optional[str] = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    manager_id: Optional[UUID] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: ProjectStatus
    planned_completion: Optional[date] = None
    actual_completion: Optional[date] = None
    repository_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ProjectMetricsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    metric_date: date

    total_tasks: int
    tasks_to_do: int
    tasks_in_progress: int
    tasks_done: int
    tasks_overdue: int
    completion_percentage: Decimal
    on_time_percentage: Decimal

    total_commits: int
    total_prs: int
    merged_prs: int
    branches_count: int
    team_members_active: int
    avg_productivity_score: Decimal

    planned_progress: Decimal
    actual_progress: Decimal
    planned_completion_date: Optional[date]
    days_remaining: int
