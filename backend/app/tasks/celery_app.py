"""Celery app, beat schedule, and task wrappers."""
import asyncio
from typing import Awaitable, TypeVar

from celery import Celery
from celery.schedules import crontab
from loguru import logger

from app.config.database import AsyncSessionLocal
from app.config.settings import settings

celery_app = Celery(
    "worksphere",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.celery_app"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
)

celery_app.conf.beat_schedule = {
    "calculate-all-performance-scores": {
        "task": "app.tasks.celery_app.calculate_all_performance_scores",
        "schedule": crontab(hour=2, minute=0),
    },
    "sync-github-commits": {
        "task": "app.tasks.celery_app.sync_github_commits",
        "schedule": crontab(minute=0),
    },
    "snapshot-project-metrics": {
        "task": "app.tasks.celery_app.snapshot_project_metrics",
        "schedule": crontab(hour=1, minute=0),
    },
}

T = TypeVar("T")


def _run(awaitable: Awaitable[T]) -> T:
    """Execute an async coroutine from within a sync Celery task."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            return asyncio.run_coroutine_threadsafe(awaitable, loop).result()
    except RuntimeError:
        pass
    return asyncio.run(awaitable)


async def _calc_scores() -> int:
    from app.services.performance_score_service import PerformanceScoreService

    async with AsyncSessionLocal() as session:
        service = PerformanceScoreService(session)
        return await service.calculate_all_scores_daily()


async def _sync_commits() -> int:
    from app.repositories import ProjectRepository
    from app.services.commit_service import CommitService

    total_new = 0
    async with AsyncSessionLocal() as session:
        projects = await ProjectRepository(session).list_all()
    for project in projects:
        async with AsyncSessionLocal() as session:
            try:
                new_commits, _ = await CommitService(session).sync_commits(project.id)
                total_new += new_commits
            except Exception as exc:  # pragma: no cover
                logger.exception(f"Sync failed for {project.id}: {exc}")
    return total_new


async def _snapshot_metrics() -> int:
    from app.services.project_metrics_service import ProjectMetricsService

    async with AsyncSessionLocal() as session:
        return await ProjectMetricsService(session).snapshot_all_projects()


@celery_app.task(name="app.tasks.celery_app.calculate_all_performance_scores")
def calculate_all_performance_scores() -> int:
    logger.info("Running calculate_all_performance_scores")
    return _run(_calc_scores())


@celery_app.task(name="app.tasks.celery_app.sync_github_commits")
def sync_github_commits() -> int:
    logger.info("Running sync_github_commits")
    return _run(_sync_commits())


@celery_app.task(name="app.tasks.celery_app.snapshot_project_metrics")
def snapshot_project_metrics() -> int:
    logger.info("Running snapshot_project_metrics")
    return _run(_snapshot_metrics())
