"""Application-level exceptions mapped to HTTP responses by route handlers."""


class AppError(Exception):
    """Base class for service-layer errors."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    """Raised when a requested entity does not exist."""


class ConflictError(AppError):
    """Raised when an operation conflicts with current state (e.g. invalid transition)."""
