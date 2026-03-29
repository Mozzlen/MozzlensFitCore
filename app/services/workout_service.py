from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import decode_cursor, encode_cursor
from app.models.workout import WorkoutModality, WorkoutSession
from app.schemas.workout import SessionCreate, SessionUpdate
from app.services.exercise_service import validate_exercise_ids


def _exercises_to_jsonb(exercises: list) -> list[dict]:
    return [e.model_dump(mode="json") for e in exercises]


async def list_sessions(
    db: AsyncSession,
    user_id: UUID,
    date_from=None,
    date_to=None,
    modality: WorkoutModality | None = None,
    goal_id: UUID | None = None,
    cursor: str | None = None,
    limit: int = 20,
) -> tuple[list[WorkoutSession], str | None, bool]:
    query = select(WorkoutSession).where(
        WorkoutSession.user_id == user_id,
        WorkoutSession.deleted_at.is_(None),
    )
    if date_from:
        query = query.where(WorkoutSession.date >= date_from)
    if date_to:
        query = query.where(WorkoutSession.date <= date_to)
    if modality:
        query = query.where(WorkoutSession.modality == modality)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(WorkoutSession.id > cursor_id)
    query = query.order_by(WorkoutSession.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def get_session(db: AsyncSession, user_id: UUID, session_id: UUID) -> WorkoutSession:
    from app.core.exceptions import NotFoundError

    result = await db.execute(
        select(WorkoutSession).where(
            WorkoutSession.id == session_id,
            WorkoutSession.user_id == user_id,
            WorkoutSession.deleted_at.is_(None),
        )
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("Workout session not found")
    return session


async def create_session(
    db: AsyncSession, user_id: UUID, data: SessionCreate
) -> WorkoutSession:
    exercise_ids = [e.exercise_id for e in data.exercises]
    await validate_exercise_ids(db, user_id, exercise_ids)

    session = WorkoutSession(
        user_id=user_id,
        title=data.title,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
        duration_minutes=data.duration_minutes,
        modality=data.modality,
        location=data.location,
        notes=data.notes,
        perceived_exertion=data.perceived_exertion,
        linked_programme_id=data.linked_programme_id,
        linked_goal_ids=data.linked_goal_ids,
        exercises=_exercises_to_jsonb(data.exercises),
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def update_session(
    db: AsyncSession, user_id: UUID, session_id: UUID, data: SessionUpdate
) -> WorkoutSession:
    session = await get_session(db, user_id, session_id)
    update_data = data.model_dump(exclude_none=True)

    if "exercises" in update_data and data.exercises is not None:
        exercise_ids = [e.exercise_id for e in data.exercises]
        await validate_exercise_ids(db, user_id, exercise_ids)
        update_data["exercises"] = _exercises_to_jsonb(data.exercises)

    for key, value in update_data.items():
        setattr(session, key, value)

    await db.commit()
    await db.refresh(session)
    return session


async def delete_session(db: AsyncSession, user_id: UUID, session_id: UUID) -> None:
    session = await get_session(db, user_id, session_id)
    session.deleted_at = datetime.now(timezone.utc)
    await db.commit()
