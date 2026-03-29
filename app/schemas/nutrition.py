from datetime import date as Date
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.nutrition import MealLabel


class NutritionTargetsSchema(BaseModel):
    calories_kcal: float
    protein_g: float
    fat_g: float
    carbs_g: float


class NutritionEntryCreate(BaseModel):
    date: Date
    meal_label: MealLabel | None = None
    food_name: str
    calories_kcal: float
    protein_g: float
    fat_g: float
    carbs_g: float
    quantity: float | None = None
    quantity_unit: str | None = None
    notes: str | None = None
    custom_fields: dict | None = None


class NutritionEntryUpdate(BaseModel):
    date: Date | None = None
    meal_label: MealLabel | None = None
    food_name: str | None = None
    calories_kcal: float | None = None
    protein_g: float | None = None
    fat_g: float | None = None
    carbs_g: float | None = None
    quantity: float | None = None
    quantity_unit: str | None = None
    notes: str | None = None
    custom_fields: dict | None = None


class NutritionEntryRead(BaseModel):
    id: UUID
    user_id: UUID
    date: Date
    meal_label: MealLabel | None
    food_name: str
    calories_kcal: float
    protein_g: float
    fat_g: float
    carbs_g: float
    quantity: float | None
    quantity_unit: str | None
    notes: str | None
    custom_fields: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DailySummaryResponse(BaseModel):
    date: Date
    total_calories: float
    total_protein: float
    total_fat: float
    total_carbs: float
    entry_count: int
    targets: NutritionTargetsSchema | None
    vs_targets: dict | None
