from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class DiscordLink(Base, TimestampMixin):
    __tablename__ = "discord_links"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    discord_user_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    fitcore_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )


class DiscordPendingLink(Base):
    __tablename__ = "discord_pending_links"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    discord_user_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(nullable=False)


class DiscordGuildConfig(Base, TimestampMixin):
    __tablename__ = "discord_guild_configs"

    guild_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    leaderboard_metric: Mapped[str] = mapped_column(String(50), nullable=False, default="volume")
