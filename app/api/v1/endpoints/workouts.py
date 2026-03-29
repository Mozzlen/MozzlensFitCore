from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.user import User
from app.models.workout import WorkoutModality
from app.schemas.workout import SessionCreate, SessionRead, SessionUpdate
from app.services import workout_service

router = APIRouter()


@router.get("", response_model=dict, summary="List workout sessions")
async def list_sessions(
    user_id: UUID,
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    modality: WorkoutModality | None = Query(None),
    goal_id: UUID | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    sessions, next_cursor, has_more = await workout_service.list_sessions(
        db, user_id, date_from, date_to, modality, goal_id, cursor, limit
    )
    return paginated(
        [SessionRead.model_validate(s).model_dump() for s in sessions],
        next_cursor,
        has_more,
    )


@router.post("", response_model=dict, status_code=201, summary="Log a workout session")
async def create_session(
    user_id: UUID,
    data: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    session = await workout_service.create_session(db, user_id, data)
    return success(SessionRead.model_validate(session).model_dump())


@router.get("/{workout_id}", response_model=dict, summary="Get a workout session")
async def get_session(
    user_id: UUID,
    workout_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    session = await workout_service.get_session(db, user_id, workout_id)
    return success(SessionRead.model_validate(session).model_dump())


@router.patch("/{workout_id}", response_model=dict, summary="Update a workout session")
async def update_session(
    user_id: UUID,
    workout_id: UUID,
    data: SessionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    session = await workout_service.update_session(db, user_id, workout_id, data)
    return success(SessionRead.model_validate(session).model_dump())


@router.delete("/{workout_id}", status_code=204, summary="Delete a workout session")
async def delete_session(
    user_id: UUID,
    workout_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    await workout_service.delete_session(db, user_id, workout_id)
