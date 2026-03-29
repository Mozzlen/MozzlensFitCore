from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.user import User
from app.schemas.weight import WeightEntryCreate, WeightEntryRead, WeightEntryUpdate
from app.services import weight_service

router = APIRouter()


@router.get("", response_model=dict, summary="List weight entries")
async def list_entries(
    user_id: UUID,
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entries, next_cursor, has_more = await weight_service.list_entries(
        db, user_id, date_from, date_to, cursor, limit
    )
    return paginated(
        [WeightEntryRead.model_validate(e).model_dump() for e in entries],
        next_cursor,
        has_more,
    )


@router.post("", response_model=dict, status_code=201, summary="Log a weight entry")
async def create_entry(
    user_id: UUID,
    data: WeightEntryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entry = await weight_service.create_entry(db, user_id, data)
    return success(WeightEntryRead.model_validate(entry).model_dump())


@router.get("/{entry_id}", response_model=dict, summary="Get a weight entry")
async def get_entry(
    user_id: UUID,
    entry_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entry = await weight_service.get_entry(db, user_id, entry_id)
    return success(WeightEntryRead.model_validate(entry).model_dump())


@router.patch("/{entry_id}", response_model=dict, summary="Update a weight entry")
async def update_entry(
    user_id: UUID,
    entry_id: UUID,
    data: WeightEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    entry = await weight_service.update_entry(db, user_id, entry_id, data)
    return success(WeightEntryRead.model_validate(entry).model_dump())


@router.delete("/{entry_id}", status_code=204, summary="Delete a weight entry")
async def delete_entry(
    user_id: UUID,
    entry_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    await weight_service.delete_entry(db, user_id, entry_id)
