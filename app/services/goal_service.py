from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.pagination import decode_cursor, encode_cursor
from app.models.goal import Goal, GoalStatus
from app.schemas.goal import GoalCreate, GoalUpdate

# Valid status transitions
_TRANSITIONS: dict[GoalStatus, set[GoalStatus]] = {
    GoalStatus.active: {GoalStatus.achieved, GoalStatus.paused, GoalStatus.abandoned},
    GoalStatus.paused: {GoalStatus.active},
    GoalStatus.achieved: set(),
    GoalStatus.abandoned: set(),
}


async def list_goals(
    db: AsyncSession,
    user_id: UUID,
    status: GoalStatus | None,
    timeframe: str | None,
    cursor: str | None,
    limit: int,
) -> tuple[list[Goal], str | None, bool]:
    query = select(Goal).where(Goal.user_id == user_id, Goal.deleted_at.is_(None))
    if status:
        query = query.where(Goal.status == status)
    if timeframe:
        query = query.where(Goal.timeframe == timeframe)
    if cursor:
        cursor_id = decode_cursor(cursor)
        query = query.where(Goal.id > cursor_id)
    query = query.order_by(Goal.id).limit(limit + 1)

    result = await db.execute(query)
    rows = list(result.scalars())
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].id) if has_more else None
    return rows, next_cursor, has_more


async def get_goal(db: AsyncSession, user_id: UUID, goal_id: UUID) -> Goal:
    result = await db.execute(
        select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id, Goal.deleted_at.is_(None))
    )
    goal = result.scalar_one_or_none()
    if goal is None:
        raise NotFoundError("Goal not found")
    return goal


async def create_goal(db: AsyncSession, user_id: UUID, data: GoalCreate) -> Goal:
    goal = Goal(
        user_id=user_id,
        title=data.title,
        description=data.description,
        category=data.category,
        timeframe=data.timeframe,
        target_date=data.target_date,
        metric=data.metric.model_dump() if data.metric else None,
        linked_programme_ids=data.linked_programme_ids,
    )
    db.add(goal)
    await db.commit()
    await db.refresh(goal)
    return goal


async def update_goal(db: AsyncSession, user_id: UUID, goal_id: UUID, data: GoalUpdate) -> Goal:
    goal = await get_goal(db, user_id, goal_id)

    if data.status is not None and data.status != goal.status:
        allowed = _TRANSITIONS.get(goal.status, set())
        if data.status not in allowed:
            raise ConflictError(
                f"Cannot transition goal from '{goal.status}' to '{data.status}'"
            )

    update_data = data.model_dump(exclude_none=True)
    if "metric" in update_data and data.metric is not None:
        update_data["metric"] = data.metric.model_dump()

    for key, value in update_data.items():
        setattr(goal, key, value)

    await db.commit()
    await db.refresh(goal)
    return goal


async def delete_goal(db: AsyncSession, user_id: UUID, goal_id: UUID) -> None:
    goal = await get_goal(db, user_id, goal_id)
    goal.deleted_at = datetime.now(timezone.utc)
    await db.commit()
