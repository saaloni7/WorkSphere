"""Commit schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CommitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: Optional[UUID] = None
    project_id: UUID
    commit_hash: str
    message: Optional[str] = None
    branch_name: Optional[str] = None
    files_changed: int
    additions: int
    deletions: int
    commit_date: datetime
    synced_at: datetime
