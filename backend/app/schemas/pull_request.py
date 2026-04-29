"""Pull request schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import PRStatus


class PullRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: Optional[UUID] = None
    project_id: UUID
    pr_number: int
    title: str
    description: Optional[str] = None
    branch_from: Optional[str] = None
    branch_to: Optional[str] = None
    status: PRStatus
    created_date: Optional[datetime] = None
    merged_date: Optional[datetime] = None
    additions: int
    deletions: int
    review_count: int
    synced_at: datetime
