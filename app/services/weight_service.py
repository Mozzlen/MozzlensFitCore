from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.pagination import decode_cursor, encode_cursor
from app.models.weight import WeightEntry
from app.schemas.weight import WeightEntryCreate, WeightEntryUpdate


async def list_entries(
    db: AsyncSession,
    user_id: UUID,
    date_from: date | None,
    date_to: date | None,
    cursor: str | None,
    limit: int,
) -> tuple[list[WeightEntry], str | None, bool]:
    query = select(WeightEntry).where(
        WeightEntry.user_id == user_id,
        WeightEntry.deleted_at.is_(None),
    )
    if date_from:
        query = query.where(WeightEntry.date >= date_from)
    if date_to:
        query = query.where(WeightEntry.date <= date_to)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(WeightEntry.id > cursor_id)
    query = query.order_by(WeightEntry.date.desc(), WeightEntry.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def get_entry(db: AsyncSession, user_id: UUID, entry_id: UUID) -> WeightEntry:
    result = await db.execute(
        select(WeightEntry).where(
            WeightEntry.id == entry_id,
            WeightEntry.user_id == user_id,
            WeightEntry.deleted_at.is_(None),
        )
    )
    entry = result.scalar_one_or_none()
    if entry is None:
        raise NotFoundError("Weight entry not found")
    return entry


async def create_entry(
    db: AsyncSession, user_id: UUID, data: WeightEntryCreate
) -> WeightEntry:
    entry = WeightEntry(
        user_id=user_id,
        date=data.date,
        weight_kg=data.weight_kg,
        notes=data.notes,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def update_entry(
    db: AsyncSession, user_id: UUID, entry_id: UUID, data: WeightEntryUpdate
) -> WeightEntry:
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
