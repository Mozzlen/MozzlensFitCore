import enum
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, SoftDeleteMixin, TimestampMixin


class ProgrammeStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    completed = "completed"
    paused = "paused"


class Programme(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "programmes"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    goal_ids: Mapped[list | None] = mapped_column(ARRAY(PG_UUID(as_uuid=True)), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    days_per_week: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[ProgrammeStatus] = mapped_column(
        SAEnum(ProgrammeStatus), nullable=False, default=ProgrammeStatus.draft
    )
    # Nested ProgrammeWeek → PlannedSession structure stored as JSONB
    weeks: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
