import enum
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class ExerciseCategory(str, enum.Enum):
    strength = "strength"
    cardio = "cardio"
    mobility = "mobility"
    skill = "skill"
    other = "other"


class ExerciseLibrary(Base, TimestampMixin):
    __tablename__ = "exercise_library"
    __table_args__ = (
        UniqueConstraint("name", "user_id", name="uq_exercise_name_user"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[ExerciseCategory] = mapped_column(SAEnum(ExerciseCategory), nullable=False)
    equipment: Mapped[list | None] = mapped_column(ARRAY(String), nullable=True)
    muscle_groups: Mapped[list | None] = mapped_column(ARRAY(String), nullable=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    user_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
