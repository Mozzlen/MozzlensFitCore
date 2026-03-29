from typing import Any


def success(data: Any, meta: dict | None = None) -> dict:
    return {"data": data, "meta": meta or {}}


def paginated(data: list, cursor: str | None, has_more: bool, total: int | None = None) -> dict:
    return {
        "data": data,
        "meta": {
            "total": total,
            "cursor": cursor,
            "has_more": has_more,
        },
    }


def error_body(code: str, message: str, details: dict | None = None) -> dict:
    return {"error": {"code": code, "message": message, "details": details or {}}}
