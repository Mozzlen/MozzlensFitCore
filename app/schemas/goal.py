from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.goal import GoalCategory, GoalStatus, GoalTimeframe


class GoalMetric(BaseModel):
    value: float
    unit: str
    metric_type: str


class GoalCreate(BaseModel):
    title: str
    description: str | None = None
    category: GoalCategory
    timeframe: GoalTimeframe
    target_date: date | None = None
    metric: GoalMetric | None = None
    linked_programme_ids: list[UUID] | None = None


class GoalUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category: GoalCategory | None = None
    timeframe: GoalTimeframe | None = None
    target_date: date | None = None
    metric: GoalMetric | None = None
    status: GoalStatus | None = None
    linked_programme_ids: list[UUID] | None = None


class GoalRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    description: str | None
    category: GoalCategory
    timeframe: GoalTimeframe
    target_date: date | None
    metric: GoalMetric | None
    status: GoalStatus
    linked_programme_ids: list[UUID] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
