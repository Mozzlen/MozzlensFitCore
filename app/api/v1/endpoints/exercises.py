from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.exercise_library import ExerciseCategory
from app.models.user import User
from app.schemas.exercise_library import ExerciseLibraryCreate, ExerciseLibraryRead
from app.services import exercise_service

router = APIRouter()


@router.get("/exercises", response_model=dict, summary="Browse global exercise library")
async def list_global_exercises(
    search: str | None = Query(None),
    category: ExerciseCategory | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    exercises, next_cursor, has_more = await exercise_service.list_global_exercises(
        db, search, category, cursor, limit
    )
    return paginated(
        [ExerciseLibraryRead.model_validate(e).model_dump() for e in exercises],
        next_cursor,
        has_more,
    )


@router.get("/users/{user_id}/exercises", response_model=dict, summary="List custom exercises")
async def list_user_exercises(
    user_id: UUID,
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    exercises, next_cursor, has_more = await exercise_service.list_user_exercises(
        db, user_id, cursor, limit
    )
    return paginated(
        [ExerciseLibraryRead.model_validate(e).model_dump() for e in exercises],
        next_cursor,
        has_more,
    )


@router.post(
    "/users/{user_id}/exercises",
    response_model=dict,
    status_code=201,
    summary="Create a custom exercise",
)
async def create_custom_exercise(
    user_id: UUID,
    data: ExerciseLibraryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    exercise = await exercise_service.create_custom_exercise(db, user_id, data)
    return success(ExerciseLibraryRead.model_validate(exercise).model_dump())
