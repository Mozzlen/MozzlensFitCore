from datetime import date as Date
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator

from app.models.workout import WorkoutModality


class SetSchema(BaseModel):
    set_number: int
    set_type: str  # working, warmup, dropset, failure, amrap
    reps_target: int | None = None
    reps_actual: int | None = None
    weight_kg: float | None = None
    rpe: float | None = None
    tempo: str | None = None
    rest_seconds: int | None = None
    notes: str | None = None


class ExerciseEntrySchema(BaseModel):
    exercise_id: UUID
    exercise_name: str
    order: int
    sets: list[SetSchema] | None = None
    duration_seconds: int | None = None
    distance_meters: float | None = None
    distance_unit: str | None = None  # m, km, miles
    pace: str | None = None
    heart_rate_avg: int | None = None
    heart_rate_max: int | None = None
    power_watts: float | None = None
    cadence_rpm: int | None = None
    custom_fields: dict | None = None
    notes: str | None = None


class SessionCreate(BaseModel):
    title: str | None = None
    date: Date
    start_time: datetime | None = None
    end_time: datetime | None = None
    duration_minutes: int | None = None
    modality: WorkoutModality
    location: str | None = None
    notes: str | None = None
    perceived_exertion: int | None = None
    linked_programme_id: UUID | None = None
    linked_goal_ids: list[UUID] | None = None
    exercises: list[ExerciseEntrySchema] = []

    @field_validator("perceived_exertion")
    @classmethod
    def validate_rpe(cls, v: int | None) -> int | None:
        if v is not None and not (1 <= v <= 10):
            raise ValueError("perceived_exertion must be between 1 and 10")
        return v


class SessionUpdate(BaseModel):
    title: str | None = None
    date: Date | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    duration_minutes: int | None = None
    modality: WorkoutModality | None = None
    location: str | None = None
    notes: str | None = None
    perceived_exertion: int | None = None
    linked_programme_id: UUID | None = None
    linked_goal_ids: list[UUID] | None = None
    exercises: list[ExerciseEntrySchema] | None = None


class SessionRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str | None
    date: Date
    start_time: datetime | None
    end_time: datetime | None
    duration_minutes: int | None
    modality: WorkoutModality
    location: str | None
    notes: str | None
    perceived_exertion: int | None
    linked_programme_id: UUID | None
    linked_goal_ids: list[UUID] | None
    exercises: list[dict]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
