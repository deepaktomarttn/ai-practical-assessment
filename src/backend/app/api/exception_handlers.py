"""Map application exceptions to consistent HTTP error responses."""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.errors import INTERNAL_SERVER_ERROR_MESSAGE
from app.exceptions import AppError, ConflictError, NotFoundError

logger = logging.getLogger(__name__)


def _normalize_detail(detail: object) -> str | list[dict[str, object]]:
    """Return API-compatible error detail payloads."""
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list):
        return detail
    return str(detail)


def _format_validation_errors(exc: RequestValidationError) -> list[dict[str, object]]:
    """Normalize Pydantic validation errors into a consistent response shape."""
    formatted: list[dict[str, object]] = []
    for error in exc.errors():
        formatted.append(
            {
                "loc": list(error.get("loc", ())),
                "msg": error.get("msg", "Validation error"),
                "type": error.get("type", "value_error"),
            }
        )
    return formatted


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized handlers that return consistent JSON error bodies.

    Handler order matters: specific types (NotFoundError, ConflictError) are
    registered before the generic AppError catch-all. The frontend ``apiClient``
    expects 422 responses as ``{detail: [{loc, msg, type}]}`` and other errors
    as ``{detail: "message"}``.
    """

    @app.exception_handler(NotFoundError)
    async def handle_not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(ConflictError)
    async def handle_conflict(_request: Request, exc: ConflictError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.message})

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": _normalize_detail(exc.detail)},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": _format_validation_errors(exc)},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled exception during %s %s",
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": INTERNAL_SERVER_ERROR_MESSAGE},
        )
