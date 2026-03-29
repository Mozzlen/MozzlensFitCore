from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, model_validator

from app.models.programme import ProgrammeStatus
from app.models.workout import WorkoutModality


class PlannedExerciseSchema(BaseModel):
    exercise_id: UUID
    exercise_name: str
    order: int
    sets_planned: int | None = None
    reps_planned: int | None = None
    notes: str | None = None


class PlannedSessionSchema(BaseModel):
    id: UUID | None = None
    day_of_week: str  # monday–sunday or day_1–day_7
    title: str
    modality: WorkoutModality
    planned_exercises: list[PlannedExerciseSchema] = []
    notes: str | None = None
    logged_workout_id: UUID | None = None
    skipped: bool = False
    skip_reason: str | None = None


class ProgrammeWeekSchema(BaseModel):
    week_number: int
    focus: str | None = None
    sessions: list[PlannedSessionSchema] = []


class ProgrammeCreate(BaseModel):
    title: str
    description: str | None = None
    goal_ids: list[UUID] | None = None
    start_date: date
    end_date: date
    days_per_week: int
    weeks: list[ProgrammeWeekSchema] = []

    @model_validator(mode="after")
    def end_after_start(self) -> "ProgrammeCreate":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class ProgrammeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    goal_ids: list[UUID] | None = None
    start_date: date | None = None
    end_date: date | None = None
    days_per_week: int | None = None
    status: ProgrammeStatus | None = None
    weeks: list[ProgrammeWeekSchema] | None = None


class ProgrammeRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    description: str | None
    goal_ids: list[UUID] | None
    start_date: date
    end_date: date
    days_per_week: int
    status: ProgrammeStatus
    weeks: list[dict]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @property
    def duration_weeks(self) -> int:
        return max(1, (self.end_date - self.start_date).days // 7)


class AdherenceSummary(BaseModel):
    programme_id: UUID
    total_sessions_planned: int
    total_sessions_logged: int
    total_sessions_skipped: int
    completion_percentage: float
    weeks: list[dict]
