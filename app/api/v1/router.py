from fastapi import APIRouter

from app.api.v1.endpoints import auth, discord, exercises, goals, nutrition, programmes, users, weight, workouts

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Auth"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(goals.router, prefix="/users/{user_id}/goals", tags=["Goals"])
router.include_router(workouts.router, prefix="/users/{user_id}/workouts", tags=["Workouts"])
router.include_router(exercises.router, tags=["Exercises"])
router.include_router(programmes.router, prefix="/users/{user_id}/programmes", tags=["Programmes"])
router.include_router(nutrition.router, prefix="/users/{user_id}/nutrition", tags=["Nutrition"])
router.include_router(weight.router, prefix="/users/{user_id}/weight", tags=["Weight"])
router.include_router(discord.router, prefix="/discord", tags=["Discord"])
