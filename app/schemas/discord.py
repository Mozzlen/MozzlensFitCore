from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class DiscordPendingLinkResponse(BaseModel):
    token: str
    link_url: str
    expires_in_seconds: int


class DiscordResolveResponse(BaseModel):
    fitcore_user_id: UUID
    discord_user_id: str


class GuildConfigRead(BaseModel):
    guild_id: str
    leaderboard_metric: str

    model_config = {"from_attributes": True}


class GuildConfigUpdate(BaseModel):
    leaderboard_metric: str


class LeaderboardEntry(BaseModel):
    discord_user_id: str
    display_name: str
    value: float
    sessions: int


class LeaderboardResponse(BaseModel):
    week_start: date
    metric: str
    entries: list[LeaderboardEntry]


class PersonalBestResponse(BaseModel):
    exercise_id: UUID
    exercise_name: str
    weight_kg: float
    reps: int
    date: date
    volume: float
