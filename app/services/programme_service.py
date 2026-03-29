from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.pagination import decode_cursor, encode_cursor
from app.models.programme import Programme, ProgrammeStatus
from app.schemas.programme import ProgrammeCreate, ProgrammeUpdate


def _weeks_to_jsonb(weeks: list) -> list[dict]:
    return [w.model_dump(mode="json") for w in weeks]


async def list_programmes(
    db: AsyncSession,
    user_id: UUID,
    status: ProgrammeStatus | None,
    cursor: str | None,
    limit: int,
) -> tuple[list[Programme], str | None, bool]:
    query = select(Programme).where(
        Programme.user_id == user_id, Programme.deleted_at.is_(None)
    )
    if status:
        query = query.where(Programme.status == status)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(Programme.id > cursor_id)
    query = query.order_by(Programme.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def get_programme(db: AsyncSession, user_id: UUID, programme_id: UUID) -> Programme:
    result = await db.execute(
        select(Programme).where(
            Programme.id == programme_id,
            Programme.user_id == user_id,
            Programme.deleted_at.is_(None),
        )
    )
    prog = result.scalar_one_or_none()
    if prog is None:
        raise NotFoundError("Programme not found")
    return prog


async def create_programme(db: AsyncSession, user_id: UUID, data: ProgrammeCreate) -> Programme:
    prog = Programme(
        user_id=user_id,
        title=data.title,
        description=data.description,
        goal_ids=data.goal_ids,
        start_date=data.start_date,
        end_date=data.end_date,
        days_per_week=data.days_per_week,
        weeks=_weeks_to_jsonb(data.weeks),
    )
    db.add(prog)
    await db.commit()
    await db.refresh(prog)
    return prog


async def update_programme(
    db: AsyncSession, user_id: UUID, programme_id: UUID, data: ProgrammeUpdate
) -> Programme:
    prog = await get_programme(db, user_id, programme_id)
    update_data = data.model_dump(exclude_none=True)
    if "weeks" in update_data and data.weeks is not None:
        update_data["weeks"] = _weeks_to_jsonb(data.weeks)

    for key, value in update_data.items():
        setattr(prog, key, value)

    await db.commit()
    await db.refresh(prog)
    return prog


async def delete_programme(db: AsyncSession, user_id: UUID, programme_id: UUID) -> None:
    prog = await get_programme(db, user_id, programme_id)
    prog.deleted_at = datetime.now(timezone.utc)
    await db.commit()


async def get_adherence(db: AsyncSession, user_id: UUID, programme_id: UUID) -> dict:
    prog = await get_programme(db, user_id, programme_id)
    weeks_data = prog.weeks or []

    total_planned = 0
    total_logged = 0
    total_skipped = 0
    week_summaries = []

    for week in weeks_data:
        sessions = week.get("sessions", [])
        planned = len(sessions)
        logged = sum(1 for s in sessions if s.get("logged_workout_id"))
        skipped = sum(1 for s in sessions if s.get("skipped"))
        total_planned += planned
        total_logged += logged
        total_skipped += skipped
        week_summaries.append({
            "week_number": week.get("week_number"),
            "planned": planned,
            "logged": logged,
            "skipped": skipped,
        })

    completion_pct = (total_logged / total_planned * 100) if total_planned > 0 else 0.0

    return {
        "programme_id": programme_id,
        "total_sessions_planned": total_planned,
        "total_sessions_logged": total_logged,
        "total_sessions_skipped": total_skipped,
        "completion_percentage": round(completion_pct, 1),
        "weeks": week_summaries,
    }
