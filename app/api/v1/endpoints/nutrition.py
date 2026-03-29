from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.nutrition import MealLabel
from app.models.user import User
from app.schemas.nutrition import (
    DailySummaryResponse,
    NutritionEntryCreate,
    NutritionEntryRead,
    NutritionEntryUpdate,
    NutritionTargetsSchema,
)
from app.services import nutrition_service

router = APIRouter()


@router.get("/entries", response_model=dict, summary="List nutrition entries")
async def list_entries(
    user_id: UUID,
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    meal_label: MealLabel | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entries, next_cursor, has_more = await nutrition_service.list_entries(
        db, user_id, date_from, date_to, meal_label, cursor, limit
    )
    return paginated(
        [NutritionEntryRead.model_validate(e).model_dump() for e in entries],
        next_cursor,
        has_more,
    )


@router.post("/entries", response_model=dict, status_code=201, summary="Log a nutrition entry")
async def create_entry(
    user_id: UUID,
    data: NutritionEntryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entry = await nutrition_service.create_entry(db, user_id, data)
    return success(NutritionEntryRead.model_validate(entry).model_dump())


@router.patch("/entries/{entry_id}", response_model=dict, summary="Update a nutrition entry")
async def update_entry(
    user_id: UUID,
    entry_id: UUID,
    data: NutritionEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entry = await nutrition_service.update_entry(db, user_id, entry_id, data)
    return success(NutritionEntryRead.model_validate(entry).model_dump())


@router.delete("/entries/{entry_id}", status_code=204, summary="Delete a nutrition entry")
async def delete_entry(
    user_id: UUID,
    entry_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    await nutrition_service.delete_entry(db, user_id, entry_id)


@router.get("/summary", response_model=dict, summary="Daily nutrition summary")
async def daily_summary(
    user_id: UUID,
    date: date = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    summary = await nutrition_service.get_daily_summary(db, user_id, date)
    return success(DailySummaryResponse(**summary).model_dump())


@router.get("/targets", response_model=dict, summary="Get daily nutrition targets")
async def get_targets(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    targets = await nutrition_service.get_targets(db, user_id)
    return success(targets.model_dump() if targets else None)


@router.put("/targets", response_model=dict, summary="Set daily nutrition targets")
async def set_targets(
    user_id: UUID,
    data: NutritionTargetsSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    targets = await nutrition_service.set_targets(db, user_id, data)
    return success(targets.model_dump())
