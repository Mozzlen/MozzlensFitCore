from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.programme import ProgrammeStatus
from app.models.user import User
from app.schemas.programme import AdherenceSummary, ProgrammeCreate, ProgrammeRead, ProgrammeUpdate
from app.services import programme_service

router = APIRouter()


@router.get("", response_model=dict, summary="List training programmes")
async def list_programmes(
    user_id: UUID,
    status: ProgrammeStatus | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    programmes, next_cursor, has_more = await programme_service.list_programmes(
        db, user_id, status, cursor, limit
    )
    return paginated(
        [ProgrammeRead.model_validate(p).model_dump() for p in programmes],
        next_cursor,
        has_more,
    )


@router.post("", response_model=dict, status_code=201, summary="Create a training programme")
async def create_programme(
    user_id: UUID,
    data: ProgrammeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    prog = await programme_service.create_programme(db, user_id, data)
    return success(ProgrammeRead.model_validate(prog).model_dump())


@router.get("/{prog_id}", response_model=dict, summary="Get a training programme")
async def get_programme(
    user_id: UUID,
    prog_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    prog = await programme_service.get_programme(db, user_id, prog_id)
    return success(ProgrammeRead.model_validate(prog).model_dump())


@router.patch("/{prog_id}", response_model=dict, summary="Update a training programme")
async def update_programme(
    user_id: UUID,
    prog_id: UUID,
    data: ProgrammeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    prog = await programme_service.update_programme(db, user_id, prog_id, data)
    return success(ProgrammeRead.model_validate(prog).model_dump())


@router.delete("/{prog_id}", status_code=204, summary="Delete a training programme")
async def delete_programme(
    user_id: UUID,
    prog_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    await programme_service.delete_programme(db, user_id, prog_id)


@router.get("/{prog_id}/adherence", response_model=dict, summary="Get programme adherence")
async def get_adherence(
    user_id: UUID,
    prog_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    adherence = await programme_service.get_adherence(db, user_id, prog_id)
    return success(adherence)
