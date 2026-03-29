"""Discord tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-29

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "discord_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("discord_user_id", sa.String(32), nullable=False),
        sa.Column("fitcore_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_discord_links_discord_user_id", "discord_links", ["discord_user_id"], unique=True)
    op.create_index("ix_discord_links_fitcore_user_id", "discord_links", ["fitcore_user_id"], unique=True)

    op.create_table(
        "discord_pending_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("discord_user_id", sa.String(32), nullable=False),
        sa.Column("token", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime, nullable=False),
    )
    op.create_index("ix_discord_pending_links_discord_user_id", "discord_pending_links", ["discord_user_id"])
    op.create_index("ix_discord_pending_links_token", "discord_pending_links", ["token"], unique=True)

    op.create_table(
        "discord_guild_configs",
        sa.Column("guild_id", sa.String(32), primary_key=True),
        sa.Column("leaderboard_metric", sa.String(50), nullable=False, server_default="volume"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("discord_guild_configs")
    op.drop_table("discord_pending_links")
    op.drop_table("discord_links")
