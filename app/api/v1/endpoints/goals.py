from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import paginated, success
from app.db.session import get_db
from app.dependencies import get_current_user, require_same_user
from app.models.goal import GoalStatus, GoalTimeframe
from app.models.user import User
from app.schemas.goal import GoalCreate, GoalRead, GoalUpdate
from app.services import goal_service

router = APIRouter()


@router.get("", response_model=dict, summary="List goals")
async def list_goals(
    user_id: UUID,
    status: GoalStatus | None = Query(None),
    timeframe: GoalTimeframe | None = Query(None),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    goals, next_cursor, has_more = await goal_service.list_goals(
        db, user_id, status, timeframe, cursor, limit
    )
    return paginated(
        [GoalRead.model_validate(g).model_dump() for g in goals],
        next_cursor,
        has_more,
    )


@router.post("", response_model=dict, status_code=201, summary="Create a goal")
async def create_goal(
    user_id: UUID,
    data: GoalCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    goal = await goal_service.create_goal(db, user_id, data)
    return success(GoalRead.model_validate(goal).model_dump())


@router.get("/{goal_id}", response_model=dict, summary="Get a goal")
async def get_goal(
    user_id: UUID,
    goal_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    goal = await goal_service.get_goal(db, user_id, goal_id)
    return success(GoalRead.model_validate(goal).model_dump())


@router.patch("/{goal_id}", response_model=dict, summary="Update a goal")
async def update_goal(
    user_id: UUID,
    goal_id: UUID,
    data: GoalUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    goal = await goal_service.update_goal(db, user_id, goal_id, data)
    return success(GoalRead.model_validate(goal).model_dump())


@router.delete("/{goal_id}", status_code=204, summary="Delete a goal")
async def delete_goal(
    user_id: UUID,
    goal_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    require_same_user(user_id, current_user)
    await goal_service.delete_goal(db, user_id, goal_id)
