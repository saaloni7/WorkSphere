"""PerformanceScore ORM model — calculated daily."""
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


class PerformanceScore(Base):
    __tablename__ = "performance_scores"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "project_id", "score_date", name="uq_score_user_project_date"
        ),
        Index("ix_score_user_date", "user_id", "score_date"),
        Index("ix_score_project_date", "project_id", "score_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    score_date: Mapped[date_type] = mapped_column(Date, nullable=False)

    commits_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    lines_added: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    lines_deleted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    productivity_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )

    tasks_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_on_time: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_late: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completion_efficiency: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )

    pr_reviews_given: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    helpful_comments: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    mentoring_sessions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    collaboration_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=0, nullable=False
    )

    overall_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)

    user = relationship("User", back_populates="performance_scores")
    project = relationship("Project", back_populates="performance_scores")
