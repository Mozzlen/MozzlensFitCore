from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.exercise_library import ExerciseCategory


class ExerciseLibraryCreate(BaseModel):
    name: str
    category: ExerciseCategory
    equipment: list[str] | None = None
    muscle_groups: list[str] | None = None


class ExerciseLibraryRead(BaseModel):
    id: UUID
    name: str
    category: ExerciseCategory
    equipment: list[str] | None
    muscle_groups: list[str] | None
    is_custom: bool
    user_id: UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}
