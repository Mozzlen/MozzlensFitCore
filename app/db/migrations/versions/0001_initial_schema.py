"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-03-28

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum types — one op.execute() per statement (asyncpg limitation)
    op.execute("DO $$ BEGIN CREATE TYPE goalcategory AS ENUM ('strength', 'endurance', 'body_composition', 'skill', 'health', 'habit', 'custom'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE goaltimeframe AS ENUM ('short_term', 'mid_term', 'long_term'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE goalstatus AS ENUM ('active', 'achieved', 'paused', 'abandoned'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE workoutmodality AS ENUM ('strength', 'cardio', 'mobility', 'skill', 'hybrid'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE exercisecategory AS ENUM ('strength', 'cardio', 'mobility', 'skill', 'other'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE programmestatus AS ENUM ('draft', 'active', 'completed', 'paused'); EXCEPTION WHEN duplicate_object THEN null; END $$")
    op.execute("DO $$ BEGIN CREATE TYPE meallabel AS ENUM ('breakfast', 'lunch', 'dinner', 'snack', 'pre_workout', 'post_workout', 'other'); EXCEPTION WHEN duplicate_object THEN null; END $$")

    # Reusable enum column types (create_type=False — types already created above)
    goalcategory    = postgresql.ENUM(name="goalcategory",    create_type=False)
    goaltimeframe   = postgresql.ENUM(name="goaltimeframe",   create_type=False)
    goalstatus      = postgresql.ENUM(name="goalstatus",      create_type=False)
    workoutmodality = postgresql.ENUM(name="workoutmodality", create_type=False)
    exercisecategory = postgresql.ENUM(name="exercisecategory", create_type=False)
    programmestatus = postgresql.ENUM(name="programmestatus", create_type=False)
    meallabel       = postgresql.ENUM(name="meallabel",       create_type=False)

    # Users
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("password_hash", sa.Text, nullable=False),
        sa.Column("nutrition_targets", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # Refresh tokens
    op.create_table(
        "refresh_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(255), nullable=False),
        sa.Column("expires_at", sa.DateTime, nullable=False),
        sa.Column("revoked_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])
    op.create_index("ix_refresh_tokens_token_hash", "refresh_tokens", ["token_hash"])

    # Goals
    op.create_table(
        "goals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("category", goalcategory, nullable=False),
        sa.Column("timeframe", goaltimeframe, nullable=False),
        sa.Column("target_date", sa.Date, nullable=True),
        sa.Column("metric", postgresql.JSONB, nullable=True),
        sa.Column("status", goalstatus, nullable=False, server_default="active"),
        sa.Column("linked_programme_ids", postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_goals_user_id", "goals", ["user_id"])

    # Exercise library
    op.create_table(
        "exercise_library",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", exercisecategory, nullable=False),
        sa.Column("equipment", postgresql.ARRAY(sa.String), nullable=True),
        sa.Column("muscle_groups", postgresql.ARRAY(sa.String), nullable=True),
        sa.Column("is_custom", sa.Boolean, nullable=False, server_default="false"),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_exercise_library_user_id", "exercise_library", ["user_id"])
    op.create_unique_constraint("uq_exercise_name_user", "exercise_library", ["name", "user_id"])

    # Workout sessions
    op.create_table(
        "workout_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=True),
        sa.Column("date", sa.Date, nullable=False),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("end_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_minutes", sa.Integer, nullable=True),
        sa.Column("modality", workoutmodality, nullable=False),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("perceived_exertion", sa.Integer, nullable=True),
        sa.Column("linked_programme_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("linked_goal_ids", postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=True),
        sa.Column("exercises", postgresql.JSONB, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_workout_sessions_user_date", "workout_sessions", ["user_id", "date"])

    # Programmes
    op.create_table(
        "programmes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("goal_ids", postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=True),
        sa.Column("start_date", sa.Date, nullable=False),
        sa.Column("end_date", sa.Date, nullable=False),
        sa.Column("days_per_week", sa.Integer, nullable=False),
        sa.Column("status", programmestatus, nullable=False, server_default="draft"),
        sa.Column("weeks", postgresql.JSONB, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_programmes_user_id", "programmes", ["user_id"])

    # Nutrition entries
    op.create_table(
        "nutrition_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("date", sa.Date, nullable=False),
        sa.Column("meal_label", meallabel, nullable=True),
        sa.Column("food_name", sa.String(255), nullable=False),
        sa.Column("calories_kcal", sa.Float, nullable=False),
        sa.Column("protein_g", sa.Float, nullable=False),
        sa.Column("fat_g", sa.Float, nullable=False),
        sa.Column("carbs_g", sa.Float, nullable=False),
        sa.Column("quantity", sa.Float, nullable=True),
        sa.Column("quantity_unit", sa.String(50), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("custom_fields", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_nutrition_entries_user_date", "nutrition_entries", ["user_id", "date"])

    # Weight entries
    op.create_table(
        "weight_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("date", sa.Date, nullable=False),
        sa.Column("weight_kg", sa.Float, nullable=False),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_weight_entries_user_date", "weight_entries", ["user_id", "date"])


def downgrade() -> None:
    op.drop_table("weight_entries")
    op.drop_table("nutrition_entries")
    op.drop_table("programmes")
    op.drop_table("workout_sessions")
    op.drop_table("exercise_library")
    op.drop_table("goals")
    op.drop_table("refresh_tokens")
    op.drop_table("users")

    for name in ["goalcategory", "goaltimeframe", "goalstatus", "workoutmodality",
                 "exercisecategory", "programmestatus", "meallabel"]:
        op.execute(f"DROP TYPE IF EXISTS {name}")
