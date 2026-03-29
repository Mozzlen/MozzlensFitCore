import base64
from uuid import UUID


def encode_cursor(id: UUID) -> str:
    return base64.urlsafe_b64encode(str(id).encode()).decode()


def decode_cursor(cursor: str) -> UUID:
    try:
        return UUID(base64.urlsafe_b64decode(cursor.encode()).decode())
    except Exception as exc:
        raise ValueError("Invalid cursor") from exc
