from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.pagination import decode_cursor, encode_cursor
from app.models.nutrition import MealLabel, NutritionEntry
from app.models.user import User
from app.schemas.nutrition import NutritionEntryCreate, NutritionEntryUpdate, NutritionTargetsSchema


async def list_entries(
    db: AsyncSession,
    user_id: UUID,
    date_from: date | None,
    date_to: date | None,
    meal_label: MealLabel | None,
    cursor: str | None,
    limit: int,
) -> tuple[list[NutritionEntry], str | None, bool]:
    query = select(NutritionEntry).where(
        NutritionEntry.user_id == user_id,
        NutritionEntry.deleted_at.is_(None),
    )
    if date_from:
        query = query.where(NutritionEntry.date >= date_from)
    if date_to:
        query = query.where(NutritionEntry.date <= date_to)
    if meal_label:
        query = query.where(NutritionEntry.meal_label == meal_label)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(NutritionEntry.id > cursor_id)
    query = query.order_by(NutritionEntry.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def get_entry(db: AsyncSession, user_id: UUID, entry_id: UUID) -> NutritionEntry:
    result = await db.execute(
        select(NutritionEntry).where(
            NutritionEntry.id == entry_id,
            NutritionEntry.user_id == user_id,
            NutritionEntry.deleted_at.is_(None),
        )
    )
    entry = result.scalar_one_or_none()
    if entry is None:
        raise NotFoundError("Nutrition entry not found")
    return entry


async def create_entry(
    db: AsyncSession, user_id: UUID, data: NutritionEntryCreate
) -> NutritionEntry:
    entry = NutritionEntry(
        user_id=user_id,
        date=data.date,
        meal_label=data.meal_label,
        food_name=data.food_name,
        calories_kcal=data.calories_kcal,
        protein_g=data.protein_g,
        fat_g=data.fat_g,
        carbs_g=data.carbs_g,
        quantity=data.quantity,
        quantity_unit=data.quantity_unit,
        notes=data.notes,
        custom_fields=data.custom_fields,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def update_entry(
    db: AsyncSession, user_id: UUID, entry_id: UUID, data: NutritionEntryUpdate
) -> NutritionEntry:
    entry = await get_entry(db, user_id, entry_id)
    for key, value in data.model_dump(exclude_none=True).items():
        setattr(entry, key, value)
    await db.commit()
    await db.refresh(entry)
    return entry


async def delete_entry(db: AsyncSession, user_id: UUID, entry_id: UUID) -> None:
    entry = await get_entry(db, user_id, entry_id)
    entry.deleted_at = datetime.now(timezone.utc)
    await db.commit()


async def get_daily_summary(db: AsyncSession, user_id: UUID, summary_date: date) -> dict:
    result = await db.execute(
        select(
            func.coalesce(func.sum(NutritionEntry.calories_kcal), 0.0).label("total_calories"),
            func.coalesce(func.sum(NutritionEntry.protein_g), 0.0).label("total_protein"),
            func.coalesce(func.sum(NutritionEntry.fat_g), 0.0).label("total_fat"),
            func.coalesce(func.sum(NutritionEntry.carbs_g), 0.0).label("total_carbs"),
            func.count(NutritionEntry.id).label("entry_count"),
        ).where(
            NutritionEntry.user_id == user_id,
            NutritionEntry.date == summary_date,
            NutritionEntry.deleted_at.is_(None),
        )
    )
    row = result.one()

    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    targets_data = user.nutrition_targets if user else None
    targets = NutritionTargetsSchema(**targets_data) if targets_data else None

    vs_targets = None
    if targets:
        vs_targets = {
            "calories": round(row.total_calories - targets.calories_kcal, 2),
            "protein_g": round(row.total_protein - targets.protein_g, 2),
            "fat_g": round(row.total_fat - targets.fat_g, 2),
            "carbs_g": round(row.total_carbs - targets.carbs_g, 2),
        }

    return {
        "date": summary_date,
        "total_calories": row.total_calories,
        "total_protein": row.total_protein,
        "total_fat": row.total_fat,
        "total_carbs": row.total_carbs,
        "entry_count": row.entry_count,
        "targets": targets,
        "vs_targets": vs_targets,
    }


async def get_targets(db: AsyncSession, user_id: UUID) -> NutritionTargetsSchema | None:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None or user.nutrition_targets is None:
        return None
    return NutritionTargetsSchema(**user.nutrition_targets)


async def set_targets(
    db: AsyncSession, user_id: UUID, data: NutritionTargetsSchema
) -> NutritionTargetsSchema:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    user.nutrition_targets = data.model_dump()
    await db.commit()
    return data
