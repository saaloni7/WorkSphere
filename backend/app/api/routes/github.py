"""GitHub integration routes."""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_admin_or_manager
from app.config.database import get_db
from app.exceptions import ResourceNotFoundError, ValidationError
from app.models.user import User
from app.repositories import (
    CommitRepository,
    ProjectRepository,
    PullRequestRepository,
)
from app.schemas.commit import CommitOut
from app.schemas.pull_request import PullRequestOut
from app.services.commit_service import CommitService
from app.services.github_service import GitHubService
from app.utils.encryption import decrypt_value
from app.utils.helpers import parse_repository_url

router = APIRouter()


@router.post("/sync", status_code=status.HTTP_202_ACCEPTED)
async def sync_project(
    project_id: UUID = Query(..., description="Project to sync"),
    db: AsyncSession = Depends(get_db),
    current: User = Depends(require_admin_or_manager),
) -> Dict[str, Any]:
    token: Optional[str] = None
    if current.github_token:
        try:
            token = decrypt_value(current.github_token)
        except ValueError:
            token = None
    new_commits, new_prs = await CommitService(db).sync_commits(project_id, github_token=token)
    return {
        "project_id": str(project_id),
        "new_commits": new_commits,
        "new_pull_requests": new_prs,
    }


@router.get("/commits", response_model=List[CommitOut])
async def list_commits(
    user_id: Optional[UUID] = None,
    project_id: Optional[UUID] = None,
    days: int = Query(7, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    repo = CommitRepository(db)
    if user_id:
        return await repo.get_by_user(user_id, days=days, project_id=project_id)
    if project_id:
        since = datetime.now(timezone.utc) - timedelta(days=days)
        return await repo.get_after_date(project_id, after=since)
    raise ValidationError("Provide either user_id or project_id")


@router.get("/pull-requests", response_model=List[PullRequestOut])
async def list_pull_requests(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await PullRequestRepository(db).get_by_project(project_id)


@router.get("/branches")
async def list_branches(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current: User = Depends(get_current_user),
):
    project = await ProjectRepository(db).get_by_id(project_id)
    if not project:
        raise ResourceNotFoundError("Project not found")
    owner, repo = parse_repository_url(project.repository_url)
    if not owner or not repo:
        raise ValidationError("Project has no GitHub repository configured")
    token = None
    if current.github_token:
        try:
            token = decrypt_value(current.github_token)
        except ValueError:
            token = None
    return await GitHubService(token=token).list_branches(owner, repo)


@router.get("/activity")
async def project_activity(
    project_id: UUID,
    timeframe: str = Query("week", pattern="^(week|month)$"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    days = 7 if timeframe == "week" else 30
    since = datetime.now(timezone.utc) - timedelta(days=days)
    commits = await CommitRepository(db).get_after_date(project_id, after=since)
    prs = await PullRequestRepository(db).get_by_project(project_id)
    recent_prs = [
        p for p in prs if p.created_date and p.created_date >= since
    ]
    total_additions = sum(c.additions for c in commits)
    total_deletions = sum(c.deletions for c in commits)
    return {
        "project_id": str(project_id),
        "timeframe": timeframe,
        "commits": len(commits),
        "additions": total_additions,
        "deletions": total_deletions,
        "pull_requests": len(recent_prs),
        "active_branches": len({c.branch_name for c in commits if c.branch_name}),
    }
