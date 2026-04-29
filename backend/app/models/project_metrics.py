"""ProjectMetrics ORM model — daily snapshot."""
import uuid
from datetime import date as date_type
from decimal import Decimal

from sqlalchemy import (
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ProjectMetrics(Base):
    __tablename__ = "project_metrics"
    __table_args__ = (
        UniqueConstraint("project_id", "metric_date", name="uq_metrics_project_date"),
        Index("ix_metrics_project_date", "project_id", "metric_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    metric_date: Mapped[date_type] = mapped_column(Date, nullable=False)

    total_tasks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_to_do: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_in_progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_done: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_overdue: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completion_percentage: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )
    on_time_percentage: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )

    total_commits: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_prs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    merged_prs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    branches_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    team_members_active: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    avg_productivity_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )

    planned_progress: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    actual_progress: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    planned_completion_date: Mapped[date_type | None] = mapped_column(Date, nullable=True)
    days_remaining: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    project = relationship("Project", back_populates="metrics")
