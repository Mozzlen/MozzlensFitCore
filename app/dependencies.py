import secrets
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User


async def get_current_user(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise UnauthorizedError("Invalid authorization header")
    token = authorization[7:]
    try:
        payload = decode_token(token)
    except ValueError:
        raise UnauthorizedError("Invalid or expired access token")

    if payload.get("type") != "access":
        raise UnauthorizedError("Invalid token type")

    user_id = payload.get("sub")
    result = await db.execute(
        select(User).where(User.id == UUID(user_id), User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise UnauthorizedError("User not found")
    return user


async def require_bot_secret(x_bot_secret: str = Header(...)) -> None:
    if not settings.FITCORE_BOT_SECRET:
        raise UnauthorizedError("Bot secret not configured")
    if not secrets.compare_digest(x_bot_secret, settings.FITCORE_BOT_SECRET):
        raise UnauthorizedError("Invalid bot secret")


def require_same_user(user_id: UUID, current_user: User = Depends(get_current_user)) -> User:
    if current_user.id != user_id:
        raise ForbiddenError("You can only access your own resources")
    return current_user
