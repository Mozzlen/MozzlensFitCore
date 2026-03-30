"""
Upsert the global exercise library from exercise_dataset.csv.

Run from the project root:
    python -m app.db.seed_exercises
"""
import asyncio
import csv
import os
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings

# ── CSV → model mapping ───────────────────────────────────────────────────────

MOVEMENT_TO_CATEGORY = {
    "compound": "strength",
    "isolation": "strength",
    "cardio": "cardio",
    "mobility": "mobility",
    "skill": "skill",
}


def _parse_row(row: dict) -> dict:
    primary = row["primary_muscle"].strip()
    secondary = [m.strip() for m in row["secondary_muscles"].split(";") if m.strip()]
    muscle_groups = [primary] + secondary if primary else secondary

    equipment_raw = row["equipment"].strip()
    equipment = [equipment_raw] if equipment_raw else []

    movement = row.get("movement_type", "").strip().lower()
    category = MOVEMENT_TO_CATEGORY.get(movement, "strength")

    return {
        "name": row["name"].strip(),
        "category": category,
        "equipment": equipment,
        "muscle_groups": muscle_groups,
        "is_custom": False,
        "user_id": None,
    }


# ── Upsert logic ──────────────────────────────────────────────────────────────

UPSERT_SQL = text("""
    INSERT INTO exercise_library (id, name, category, equipment, muscle_groups, is_custom, user_id, created_at, updated_at)
    VALUES (gen_random_uuid(), :name, :category, :equipment, :muscle_groups, false, NULL, now(), now())
    ON CONFLICT (name) WHERE user_id IS NULL
    DO UPDATE SET
        category     = EXCLUDED.category,
        equipment    = EXCLUDED.equipment,
        muscle_groups = EXCLUDED.muscle_groups,
        updated_at   = now()
""")


async def seed(csv_path: Path, reset: bool = False) -> None:
    db_url = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
    engine = create_async_engine(db_url, echo=False)

    # Ensure the partial unique index exists (safe to run multiple times)
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE UNIQUE INDEX IF NOT EXISTS uq_exercise_name_global
            ON exercise_library (name)
            WHERE user_id IS NULL
        """))

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    async with async_session() as session:
        if reset:
            result = await session.execute(
                text("DELETE FROM exercise_library WHERE user_id IS NULL")
            )
            print(f"Deleted {result.rowcount} existing global exercises")

        inserted = updated = 0

        for row in rows:
            parsed = _parse_row(row)
            result = await session.execute(
                text("SELECT id FROM exercise_library WHERE name = :name AND user_id IS NULL"),
                {"name": parsed["name"]},
            )
            exists = result.scalar_one_or_none() is not None

            await session.execute(UPSERT_SQL, {
                "name": parsed["name"],
                "category": parsed["category"],
                "equipment": parsed["equipment"],
                "muscle_groups": parsed["muscle_groups"],
            })

            if exists:
                updated += 1
            else:
                inserted += 1

        await session.commit()

    await engine.dispose()
    print(f"Done — {inserted} inserted, {updated} updated")


if __name__ == "__main__":
    import sys
    reset = "--reset" in sys.argv
    # Accept optional path argument, otherwise default to production dataset
    path_args = [a for a in sys.argv[1:] if not a.startswith("--")]
    csv_name = path_args[0] if path_args else "production_exercise_dataset.csv"
    csv_path = Path(__file__).parents[2] / csv_name
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found at {csv_path}")
    asyncio.run(seed(csv_path, reset=reset))
