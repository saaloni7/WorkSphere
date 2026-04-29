"""GitHub API integration."""
from typing import Any, Dict, List, Optional

import httpx
from loguru import logger

from app.config.settings import settings
from app.exceptions import GitHubIntegrationError


class GitHubService:
    def __init__(self, token: Optional[str] = None) -> None:
        self.token = token
        self.base_url = settings.github_api_url

    @property
    def _headers(self) -> Dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def exchange_oauth_code(self, code: str) -> str:
        if not settings.github_client_id or not settings.github_client_secret:
            raise GitHubIntegrationError("GitHub OAuth not configured")
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "code": code,
                    "redirect_uri": settings.github_redirect_uri,
                },
            )
        if response.status_code != 200:
            raise GitHubIntegrationError(
                f"Failed to exchange code: {response.status_code} {response.text}"
            )
        payload = response.json()
        access_token = payload.get("access_token")
        if not access_token:
            raise GitHubIntegrationError(
                f"GitHub did not return access_token: {payload}"
            )
        return access_token

    async def get_authenticated_user(self) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(f"{self.base_url}/user", headers=self._headers)
        if response.status_code != 200:
            raise GitHubIntegrationError(f"GitHub user lookup failed: {response.text}")
        return response.json()

    async def list_commits(
        self, owner: str, repo: str, per_page: int = 100, max_pages: int = 5
    ) -> List[Dict[str, Any]]:
        commits: List[Dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=30) as client:
            for page in range(1, max_pages + 1):
                response = await client.get(
                    f"{self.base_url}/repos/{owner}/{repo}/commits",
                    headers=self._headers,
                    params={"per_page": per_page, "page": page},
                )
                if response.status_code == 404:
                    raise GitHubIntegrationError("Repository not found")
                if response.status_code == 403:
                    logger.warning("GitHub rate limit hit while listing commits")
                    break
                if response.status_code != 200:
                    raise GitHubIntegrationError(
                        f"GitHub list commits failed: {response.status_code} {response.text}"
                    )
                batch = response.json()
                if not batch:
                    break
                commits.extend(batch)
                if len(batch) < per_page:
                    break
        return commits

    async def get_commit_detail(
        self, owner: str, repo: str, sha: str
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/commits/{sha}",
                headers=self._headers,
            )
        if response.status_code != 200:
            raise GitHubIntegrationError(
                f"Failed to fetch commit detail: {response.status_code}"
            )
        return response.json()

    async def list_pull_requests(
        self, owner: str, repo: str, state: str = "all", per_page: int = 100
    ) -> List[Dict[str, Any]]:
        prs: List[Dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=30) as client:
            for page in range(1, 6):
                response = await client.get(
                    f"{self.base_url}/repos/{owner}/{repo}/pulls",
                    headers=self._headers,
                    params={"state": state, "per_page": per_page, "page": page},
                )
                if response.status_code == 404:
                    raise GitHubIntegrationError("Repository not found")
                if response.status_code == 403:
                    break
                if response.status_code != 200:
                    raise GitHubIntegrationError(
                        f"GitHub list PRs failed: {response.status_code} {response.text}"
                    )
                batch = response.json()
                if not batch:
                    break
                prs.extend(batch)
                if len(batch) < per_page:
                    break
        return prs

    async def list_branches(self, owner: str, repo: str) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/branches",
                headers=self._headers,
                params={"per_page": 100},
            )
        if response.status_code != 200:
            raise GitHubIntegrationError(
                f"GitHub list branches failed: {response.status_code}"
            )
        return response.json()

    async def list_pr_reviews(
        self, owner: str, repo: str, pr_number: int
    ) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}/reviews",
                headers=self._headers,
            )
        if response.status_code != 200:
            return []
        return response.json()
