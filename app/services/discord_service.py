import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.models.discord import DiscordGuildConfig, DiscordLink, DiscordPendingLink
from app.models.user import User


# ── Registration ──────────────────────────────────────────────────────────────

async def create_pending_link(db: AsyncSession, discord_user_id: str) -> dict:
    """Generate a one-time token the user clicks to link their FitCore account."""
    # Invalidate any existing pending links for this discord user
    existing = await db.execute(
        select(DiscordPendingLink).where(DiscordPendingLink.discord_user_id == discord_user_id)
    )
    for row in existing.scalars():
        await db.delete(row)

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    pending = DiscordPendingLink(
        discord_user_id=discord_user_id,
        token=token,
        expires_at=expires_at,
    )
    db.add(pending)
    await db.commit()

    base_url = settings.FITCORE_BOT_SECRET and "http://localhost:8000"  # replaced by real URL in prod
    link_url = f"{base_url}/discord/connect?token={token}"

    return {"token": token, "link_url": link_url, "expires_in_seconds": 600}


async def finalize_link(db: AsyncSession, token: str, fitcore_user_id: UUID) -> DiscordLink:
    """Called after user authenticates on the web. Links accounts."""
    result = await db.execute(
        select(DiscordPendingLink).where(DiscordPendingLink.token == token)
    )
    pending = result.scalar_one_or_none()
    if pending is None:
        raise NotFoundError("Link token not found or already used")

    if pending.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        await db.delete(pending)
        await db.commit()
        raise NotFoundError("Link token has expired. Run /register again.")

    # Check if this Discord account is already linked
    existing = await db.execute(
        select(DiscordLink).where(DiscordLink.discord_user_id == pending.discord_user_id)
    )
    if existing.scalar_one_or_none():
        raise ConflictError("This Discord account is already linked to a FitCore account")

    link = DiscordLink(
        discord_user_id=pending.discord_user_id,
        fitcore_user_id=fitcore_user_id,
    )
    db.add(link)
    await db.delete(pending)
    await db.commit()
    await db.refresh(link)
    return link


async def delete_link(db: AsyncSession, discord_user_id: str) -> None:
    result = await db.execute(
        select(DiscordLink).where(DiscordLink.discord_user_id == discord_user_id)
    )
    link = result.scalar_one_or_none()
    if link:
        await db.delete(link)
        await db.commit()


async def resolve_user(db: AsyncSession, discord_user_id: str) -> DiscordLink | None:
    result = await db.execute(
        select(DiscordLink).where(DiscordLink.discord_user_id == discord_user_id)
    )
    return result.scalar_one_or_none()


# ── Guild Config ──────────────────────────────────────────────────────────────

async def get_guild_config(db: AsyncSession, guild_id: str) -> DiscordGuildConfig:
    result = await db.execute(
        select(DiscordGuildConfig).where(DiscordGuildConfig.guild_id == guild_id)
    )
    config = result.scalar_one_or_none()
    if config is None:
        # Auto-create with defaults
        config = DiscordGuildConfig(guild_id=guild_id, leaderboard_metric="volume")
        db.add(config)
        await db.commit()
        await db.refresh(config)
    return config


async def update_guild_config(
    db: AsyncSession, guild_id: str, leaderboard_metric: str
) -> DiscordGuildConfig:
    config = await get_guild_config(db, guild_id)
    config.leaderboard_metric = leaderboard_metric
    await db.commit()
    await db.refresh(config)
    return config


# ── Personal Best ─────────────────────────────────────────────────────────────

async def get_personal_best(
    db: AsyncSession, user_id: UUID, exercise_id: UUID
) -> dict | None:
    """
    Find the best working set for an exercise from JSONB workout data.
    Returns the set with highest weight_kg, breaking ties by reps_actual.
    """
    query = text("""
        SELECT
            ws.date,
            ex_entry->>'exercise_name' AS exercise_name,
            (s->>'weight_kg')::float AS weight_kg,
            (s->>'reps_actual')::int AS reps_actual
        FROM workout_sessions ws,
             jsonb_array_elements(ws.exercises) AS ex_entry,
             jsonb_array_elements(ex_entry->'sets') AS s
        WHERE ws.user_id = :user_id
          AND ws.deleted_at IS NULL
          AND ex_entry->>'exercise_id' = :exercise_id
          AND s->>'set_type' = 'working'
          AND (s->>'weight_kg') IS NOT NULL
          AND (s->>'reps_actual') IS NOT NULL
        ORDER BY weight_kg DESC, reps_actual DESC
        LIMIT 1
    """)

    result = await db.execute(
        query, {"user_id": str(user_id), "exercise_id": str(exercise_id)}
    )
    row = result.fetchone()
    if row is None:
        return None

    return {
        "exercise_id": exercise_id,
        "exercise_name": row.exercise_name,
        "weight_kg": row.weight_kg,
        "reps": row.reps_actual,
        "date": row.date,
        "volume": row.weight_kg * row.reps_actual,
    }


# ── Leaderboard ───────────────────────────────────────────────────────────────

async def get_leaderboard(
    db: AsyncSession,
    discord_user_ids: list[str],
    week_start: str,
    metric: str,
) -> list[dict]:
    """
    Returns ranked leaderboard entries for a list of Discord user IDs.
    week_start: ISO date string (Monday of the week).
    metric: 'volume' | 'sessions' | 'protein_consistency' | 'cardio_kcal'
    """
    if not discord_user_ids:
        return []

    # Resolve discord_user_ids → fitcore_user_ids + display names
    links_result = await db.execute(
        select(DiscordLink).where(DiscordLink.discord_user_id.in_(discord_user_ids))
    )
    links = links_result.scalars().all()
    if not links:
        return []

    fitcore_ids = [str(link.fitcore_user_id) for link in links]
    discord_map = {str(link.fitcore_user_id): link.discord_user_id for link in links}

    # Fetch display names
    users_result = await db.execute(
        select(User.id, User.display_name).where(User.id.in_([link.fitcore_user_id for link in links]))
    )
    name_map = {str(row.id): row.display_name for row in users_result}

    entries = []

    if metric == "volume":
        query = text("""
            SELECT
                ws.user_id::text,
                COUNT(DISTINCT ws.id) AS sessions,
                COALESCE(SUM(
                    (s->>'weight_kg')::float * (s->>'reps_actual')::int
                ), 0) AS total_volume
            FROM workout_sessions ws,
                 jsonb_array_elements(ws.exercises) AS ex_entry,
                 jsonb_array_elements(ex_entry->'sets') AS s
            WHERE ws.user_id = ANY(:user_ids)
              AND ws.deleted_at IS NULL
              AND ws.date >= :week_start
              AND ws.modality IN ('strength', 'hybrid')
              AND s->>'set_type' = 'working'
              AND (s->>'weight_kg') IS NOT NULL
              AND (s->>'reps_actual') IS NOT NULL
            GROUP BY ws.user_id
        """)
        result = await db.execute(query, {"user_ids": fitcore_ids, "week_start": week_start})
        rows = result.fetchall()
        for row in rows:
            uid = row.user_id
            entries.append({
                "discord_user_id": discord_map.get(uid, uid),
                "display_name": name_map.get(uid, "Unknown"),
                "value": float(row.total_volume),
                "sessions": int(row.sessions),
            })

    elif metric == "sessions":
        query = text("""
            SELECT user_id::text, COUNT(*) AS sessions
            FROM workout_sessions
            WHERE user_id = ANY(:user_ids)
              AND deleted_at IS NULL
              AND date >= :week_start
            GROUP BY user_id
        """)
        result = await db.execute(query, {"user_ids": fitcore_ids, "week_start": week_start})
        for row in result.fetchall():
            uid = row.user_id
            entries.append({
                "discord_user_id": discord_map.get(uid, uid),
                "display_name": name_map.get(uid, "Unknown"),
                "value": float(row.sessions),
                "sessions": int(row.sessions),
            })

    elif metric == "protein_consistency":
        query = text("""
            SELECT
                ne.user_id::text,
                COUNT(DISTINCT ne.date) AS sessions,
                SUM(CASE WHEN daily.protein_g >= u.nutrition_targets->>'protein_g'::float THEN 1 ELSE 0 END) AS days_hit
            FROM (
                SELECT user_id, date, SUM(protein_g) AS protein_g
                FROM nutrition_entries
                WHERE user_id = ANY(:user_ids)
                  AND deleted_at IS NULL
                  AND date >= :week_start
                GROUP BY user_id, date
            ) daily
            JOIN users u ON u.id = daily.user_id
            GROUP BY daily.user_id
        """)
        result = await db.execute(query, {"user_ids": fitcore_ids, "week_start": week_start})
        for row in result.fetchall():
            uid = row.user_id
            entries.append({
                "discord_user_id": discord_map.get(uid, uid),
                "display_name": name_map.get(uid, "Unknown"),
                "value": float(row.days_hit or 0),
                "sessions": int(row.sessions or 0),
            })

    elif metric == "cardio_kcal":
        # Use duration_minutes as a proxy (no kcal field on sessions yet)
        query = text("""
            SELECT user_id::text, COUNT(*) AS sessions, SUM(duration_minutes) AS total_minutes
            FROM workout_sessions
            WHERE user_id = ANY(:user_ids)
              AND deleted_at IS NULL
              AND date >= :week_start
              AND modality = 'cardio'
            GROUP BY user_id
        """)
        result = await db.execute(query, {"user_ids": fitcore_ids, "week_start": week_start})
        for row in result.fetchall():
            uid = row.user_id
            entries.append({
                "discord_user_id": discord_map.get(uid, uid),
                "display_name": name_map.get(uid, "Unknown"),
                "value": float(row.total_minutes or 0),
                "sessions": int(row.sessions),
            })

    entries.sort(key=lambda e: e["value"], reverse=True)
    return entries
