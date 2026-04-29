"""Performance trend record ORM model."""
import uuid
from datetime import date as date_type
from decimal import Decimal

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, Index, Numeric
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base
from app.models.enums import PerformanceTrend


class PerformanceTrendRecord(Base):
    __tablename__ = "performance_trends"
    __table_args__ = (Index("ix_trend_user_date", "user_id", "score_date"),)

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
    previous_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    current_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    change_points: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    trend: Mapped[PerformanceTrend] = mapped_column(
        SAEnum(PerformanceTrend, name="performance_trend"),
        default=PerformanceTrend.STABLE,
        nullable=False,
    )

    user = relationship("User", back_populates="performance_trends")
