from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.responses import error_body


class NotFoundError(Exception):
    def __init__(self, message: str = "Resource not found"):
        self.message = message


class ForbiddenError(Exception):
    def __init__(self, message: str = "Forbidden"):
        self.message = message


class ConflictError(Exception):
    def __init__(self, message: str = "Conflict"):
        self.message = message


class UnauthorizedError(Exception):
    def __init__(self, message: str = "Unauthorized"):
        self.message = message


async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content=error_body("NOT_FOUND", exc.message))


async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
    return JSONResponse(status_code=403, content=error_body("FORBIDDEN", exc.message))


async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content=error_body("CONFLICT", exc.message))


async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content=error_body("UNAUTHORIZED", exc.message),
        headers={"WWW-Authenticate": "Bearer"},
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    details = {}
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        details[field] = error["msg"]
    return JSONResponse(
        status_code=422,
        content=error_body("VALIDATION_ERROR", "Request validation failed", details),
    )


def register_exception_handlers(app) -> None:
    app.add_exception_handler(NotFoundError, not_found_handler)
    app.add_exception_handler(ForbiddenError, forbidden_handler)
    app.add_exception_handler(ConflictError, conflict_handler)
    app.add_exception_handler(UnauthorizedError, unauthorized_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
