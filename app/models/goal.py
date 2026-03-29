import enum
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, SoftDeleteMixin, TimestampMixin


class GoalCategory(str, enum.Enum):
    strength = "strength"
    endurance = "endurance"
    body_composition = "body_composition"
    skill = "skill"
    health = "health"
    habit = "habit"
    custom = "custom"


class GoalTimeframe(str, enum.Enum):
    short_term = "short_term"
    mid_term = "mid_term"
    long_term = "long_term"


class GoalStatus(str, enum.Enum):
    active = "active"
    achieved = "achieved"
    paused = "paused"
    abandoned = "abandoned"


class Goal(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "goals"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[GoalCategory] = mapped_column(SAEnum(GoalCategory), nullable=False)
    timeframe: Mapped[GoalTimeframe] = mapped_column(SAEnum(GoalTimeframe), nullable=False)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    metric: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    status: Mapped[GoalStatus] = mapped_column(
        SAEnum(GoalStatus), nullable=False, default=GoalStatus.active
    )
    linked_programme_ids: Mapped[list | None] = mapped_column(ARRAY(PG_UUID(as_uuid=True)), nullable=True)
