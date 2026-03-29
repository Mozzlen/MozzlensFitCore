from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import decode_cursor, encode_cursor
from app.models.exercise_library import ExerciseCategory, ExerciseLibrary
from app.schemas.exercise_library import ExerciseLibraryCreate


async def list_global_exercises(
    db: AsyncSession,
    search: str | None,
    category: ExerciseCategory | None,
    cursor: str | None,
    limit: int,
) -> tuple[list[ExerciseLibrary], str | None, bool]:
    query = select(ExerciseLibrary).where(ExerciseLibrary.is_custom.is_(False))
    if search:
        query = query.where(ExerciseLibrary.name.ilike(f"%{search}%"))
    if category:
        query = query.where(ExerciseLibrary.category == category)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(ExerciseLibrary.id > cursor_id)
    query = query.order_by(ExerciseLibrary.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def list_user_exercises(
    db: AsyncSession,
    user_id: UUID,
    cursor: str | None,
    limit: int,
) -> tuple[list[ExerciseLibrary], str | None, bool]:
    query = (
        select(ExerciseLibrary)
        .where(ExerciseLibrary.is_custom.is_(True), ExerciseLibrary.user_id == user_id)
    )
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(ExerciseLibrary.id > cursor_id)
    query = query.order_by(ExerciseLibrary.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def create_custom_exercise(
    db: AsyncSession, user_id: UUID, data: ExerciseLibraryCreate
) -> ExerciseLibrary:
    existing = await db.execute(
        select(ExerciseLibrary).where(
            ExerciseLibrary.name == data.name,
            ExerciseLibrary.user_id == user_id,
            ExerciseLibrary.is_custom.is_(True),
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError(f"Custom exercise '{data.name}' already exists")

    exercise = ExerciseLibrary(
        name=data.name,
        category=data.category,
        equipment=data.equipment,
        muscle_groups=data.muscle_groups,
        is_custom=True,
        user_id=user_id,
    )
    db.add(exercise)
    await db.commit()
    await db.refresh(exercise)
    return exercise


async def validate_exercise_ids(
    db: AsyncSession, user_id: UUID, exercise_ids: list[UUID]
) -> None:
    """Raise if any exercise_id is not accessible to the user."""
    if not exercise_ids:
        return
    result = await db.execute(
        select(ExerciseLibrary.id).where(
            ExerciseLibrary.id.in_(exercise_ids),
            or_(
                ExerciseLibrary.is_custom.is_(False),
                ExerciseLibrary.user_id == user_id,
            ),
        )
    )
    found_ids = {row[0] for row in result}
    missing = set(exercise_ids) - found_ids
    if missing:
        raise NotFoundError(f"Exercise IDs not found: {[str(i) for i in missing]}")
