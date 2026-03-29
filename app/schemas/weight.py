from datetime import date as Date
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator


class WeightEntryCreate(BaseModel):
    date: Date
    weight_kg: float
    notes: str | None = None

    @field_validator("weight_kg")
    @classmethod
    def weight_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("weight_kg must be greater than 0")
        return v


class WeightEntryUpdate(BaseModel):
    date: Date | None = None
    weight_kg: float | None = None
    notes: str | None = None


class WeightEntryRead(BaseModel):
    id: UUID
    user_id: UUID
    date: Date
    weight_kg: float
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
