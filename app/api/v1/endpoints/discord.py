from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success
from app.db.session import get_db
from app.dependencies import get_current_user, require_bot_secret
from app.models.user import User
from app.schemas.discord import (
    DiscordPendingLinkResponse,
    DiscordResolveResponse,
    GuildConfigRead,
    GuildConfigUpdate,
    LeaderboardResponse,
    PersonalBestResponse,
)
from app.services import discord_service

router = APIRouter()


@router.post(
    "/link/pending",
    response_model=dict,
    status_code=201,
    summary="Create a pending Discord link token",
    dependencies=[Depends(require_bot_secret)],
)
async def create_pending_link(
    discord_user_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    result = await discord_service.create_pending_link(db, discord_user_id)
    return success(DiscordPendingLinkResponse(**result).model_dump())


@router.get(
    "/link/callback",
    response_model=dict,
    summary="Finalise Discord account link after web authentication",
)
async def finalize_link(
    token: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    link = await discord_service.finalize_link(db, token, current_user.id)
    return success({"discord_user_id": link.discord_user_id, "fitcore_user_id": str(link.fitcore_user_id)})


@router.delete(
    "/link",
    status_code=204,
    summary="Unlink a Discord account",
    dependencies=[Depends(require_bot_secret)],
)
async def delete_link(
    discord_user_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    await discord_service.delete_link(db, discord_user_id)


@router.get(
    "/resolve",
    response_model=dict,
    summary="Resolve Discord user ID to FitCore user ID",
    dependencies=[Depends(require_bot_secret)],
)
async def resolve_user(
    discord_user_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    from app.core.exceptions import NotFoundError
    link = await discord_service.resolve_user(db, discord_user_id)
    if link is None:
        raise NotFoundError("Discord account not linked")
    return success(DiscordResolveResponse(
        fitcore_user_id=link.fitcore_user_id,
        discord_user_id=link.discord_user_id,
    ).model_dump())


@router.get(
    "/leaderboard",
    response_model=dict,
    summary="Get weekly leaderboard for a Discord guild",
    dependencies=[Depends(require_bot_secret)],
)
async def get_leaderboard(
    discord_user_ids: str = Query(..., description="Comma-separated Discord user IDs"),
    week_start: date = Query(..., description="ISO date of Monday of the week"),
    metric: str = Query("volume"),
    db: AsyncSession = Depends(get_db),
):
    ids = [uid.strip() for uid in discord_user_ids.split(",") if uid.strip()]
    entries = await discord_service.get_leaderboard(db, ids, str(week_start), metric)
    return success(LeaderboardResponse(
        week_start=week_start,
        metric=metric,
        entries=entries,
    ).model_dump())


@router.get(
    "/guild-config/{guild_id}",
    response_model=dict,
    summary="Get guild leaderboard config",
    dependencies=[Depends(require_bot_secret)],
)
async def get_guild_config(
    guild_id: str,
    db: AsyncSession = Depends(get_db),
):
    config = await discord_service.get_guild_config(db, guild_id)
    return success(GuildConfigRead.model_validate(config).model_dump())


@router.put(
    "/guild-config/{guild_id}",
    response_model=dict,
    summary="Update guild leaderboard config",
    dependencies=[Depends(require_bot_secret)],
)
async def update_guild_config(
    guild_id: str,
    data: GuildConfigUpdate,
    db: AsyncSession = Depends(get_db),
):
    config = await discord_service.update_guild_config(db, guild_id, data.leaderboard_metric)
    return success(GuildConfigRead.model_validate(config).model_dump())
