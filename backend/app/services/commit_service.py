"""Commit synchronization and querying."""
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import (
    GitHubIntegrationError,
    ResourceNotFoundError,
    ValidationError,
)
from app.models.commit import Commit
from app.models.enums import PRStatus
from app.models.pull_request import PullRequest
from app.repositories import (
    CommitRepository,
    ProjectRepository,
    PullRequestRepository,
    UserRepository,
)
from app.services.github_service import GitHubService
from app.utils.encryption import decrypt_value
from app.utils.helpers import parse_repository_url


class CommitService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = CommitRepository(session)
        self.pr_repo = PullRequestRepository(session)
        self.project_repo = ProjectRepository(session)
        self.user_repo = UserRepository(session)

    async def sync_commits(
        self, project_id: UUID, github_token: Optional[str] = None
    ) -> Tuple[int, int]:
        """Sync commits and PRs for a project. Returns (new_commits, new_prs)."""
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise ResourceNotFoundError("Project not found")
        owner, repo = parse_repository_url(project.repository_url)
        if not owner or not repo:
            raise ValidationError("Project repository_url is missing or invalid")

        token = github_token
        if not token and project.manager_id:
            manager = await self.user_repo.get_by_id(project.manager_id)
            if manager and manager.github_token:
                try:
                    token = decrypt_value(manager.github_token)
                except ValueError:
                    logger.warning("Failed to decrypt manager GitHub token")

        github = GitHubService(token=token)
        new_commits = await self._sync_commits_inner(github, project_id, owner, repo)
        new_prs = await self._sync_prs_inner(github, project_id, owner, repo)
        await self.session.commit()
        return new_commits, new_prs

    async def _sync_commits_inner(
        self, github: GitHubService, project_id: UUID, owner: str, repo: str
    ) -> int:
        try:
            commits = await github.list_commits(owner, repo)
        except GitHubIntegrationError as exc:
            logger.error(f"Commit sync failed: {exc}")
            raise
        new_count = 0
        for raw in commits:
            sha = raw.get("sha")
            if not sha:
                continue
            existing = await self.repo.get_by_hash(sha)
            if existing:
                continue
            commit_meta = raw.get("commit", {}) or {}
            author_meta = commit_meta.get("author", {}) or {}
            try:
                detail = await github.get_commit_detail(owner, repo, sha)
            except GitHubIntegrationError:
                detail = raw
            stats = detail.get("stats", {}) or {}
            files = detail.get("files", []) or []
            user_id = await self._resolve_user_id(raw)
            commit_date = self._parse_date(author_meta.get("date"))
            commit = Commit(
                user_id=user_id,
                project_id=project_id,
                commit_hash=sha,
                message=commit_meta.get("message"),
                branch_name=raw.get("branch_name"),
                files_changed=len(files),
                additions=int(stats.get("additions", 0) or 0),
                deletions=int(stats.get("deletions", 0) or 0),
                commit_date=commit_date,
            )
            self.session.add(commit)
            new_count += 1
        await self.session.flush()
        return new_count

    async def _sync_prs_inner(
        self, github: GitHubService, project_id: UUID, owner: str, repo: str
    ) -> int:
        try:
            prs = await github.list_pull_requests(owner, repo)
        except GitHubIntegrationError as exc:
            logger.error(f"PR sync failed: {exc}")
            raise
        new_count = 0
        for raw in prs:
            pr_number = raw.get("number")
            if pr_number is None:
                continue
            existing = await self.pr_repo.get_by_project_number(project_id, pr_number)
            user_id = await self._resolve_pr_user(raw)
            status = self._map_pr_status(raw)
            additions = int(raw.get("additions", 0) or 0)
            deletions = int(raw.get("deletions", 0) or 0)
            review_count = 0
            try:
                reviews = await github.list_pr_reviews(owner, repo, pr_number)
                review_count = len(reviews)
            except GitHubIntegrationError:
                review_count = 0
            data = {
                "user_id": user_id,
                "project_id": project_id,
                "pr_number": pr_number,
                "title": raw.get("title", "")[:512],
                "description": raw.get("body"),
                "branch_from": (raw.get("head") or {}).get("ref"),
                "branch_to": (raw.get("base") or {}).get("ref"),
                "status": status,
                "created_date": self._parse_date(raw.get("created_at")),
                "merged_date": self._parse_date(raw.get("merged_at")),
                "additions": additions,
                "deletions": deletions,
                "review_count": review_count,
            }
            if existing:
                for key, value in data.items():
                    setattr(existing, key, value)
            else:
                self.session.add(PullRequest(**data))
                new_count += 1
        await self.session.flush()
        return new_count

    async def _resolve_user_id(self, commit_raw: dict) -> Optional[UUID]:
        author = commit_raw.get("author")
        if author and author.get("login"):
            user = await self.user_repo.get_by_github_username(author["login"])
            if user:
                return user.id
        commit_meta = commit_raw.get("commit", {}) or {}
        author_meta = commit_meta.get("author", {}) or {}
        email = author_meta.get("email")
        if email:
            user = await self.user_repo.get_by_email(email)
            if user:
                return user.id
        return None

    async def _resolve_pr_user(self, pr_raw: dict) -> Optional[UUID]:
        user = pr_raw.get("user")
        if user and user.get("login"):
            db_user = await self.user_repo.get_by_github_username(user["login"])
            if db_user:
                return db_user.id
        return None

    @staticmethod
    def _map_pr_status(raw: dict) -> PRStatus:
        if raw.get("draft"):
            return PRStatus.DRAFT
        if raw.get("merged_at"):
            return PRStatus.MERGED
        if raw.get("state") == "closed":
            return PRStatus.CLOSED
        return PRStatus.OPEN

    @staticmethod
    def _parse_date(value) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            return None

    async def get_user_commits(
        self, user_id: UUID, days: int = 30, project_id: Optional[UUID] = None
    ) -> List[Commit]:
        return await self.repo.get_by_user(user_id, days=days, project_id=project_id)

    async def count_commits_by_user(self, project_id: UUID) -> Dict[UUID, int]:
        return await self.repo.count_by_user(project_id)

    async def get_commits_over_time(
        self, project_id: UUID, days: int = 7
    ) -> List[tuple]:
        return await self.repo.commits_per_day(project_id, days=days)
