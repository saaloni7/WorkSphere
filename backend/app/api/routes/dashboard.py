"""Dashboard and team performance routes."""
from datetime import timedelta
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config.database import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.schemas.performance import (
    TeamPerformanceItem,
    WeeklyPerformanceComparison,
)
from app.services.performance_score_service import PerformanceScoreService
from app.services.project_metrics_service import ProjectMetricsService

router = APIRouter()


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    project_id: UUID = Query(..., description="Project to load dashboard for"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> DashboardResponse:
    return await ProjectMetricsService(db).get_dashboard_data(project_id)


@router.get("/team-performance", response_model=List[TeamPerformanceItem])
async def team_performance(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await ProjectMetricsService(db).get_team_performance(project_id)


@router.get("/team-performance/weekly", response_model=List[WeeklyPerformanceComparison])
async def team_performance_weekly(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    rows = await PerformanceScoreService(db).weekly_comparison(project_id)
    from app.repositories import UserRepository

    repo = UserRepository(db)
    enriched: List[WeeklyPerformanceComparison] = []
    for row in rows:
        user = await repo.get_by_id(row["user_id"])
        if not user:
            continue
        enriched.append(
            WeeklyPerformanceComparison(
                user_id=user.id,
                full_name=user.full_name,
                current_week_score=row["current_week_score"],
                previous_week_score=row["previous_week_score"],
                change_points=row["change_points"],
                trend=row["trend"],
            )
        )
    return enriched
