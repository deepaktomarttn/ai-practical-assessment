"""FastAPI dependency injection helpers."""

from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.exceptions import AppError
from app.services import CommentService, TicketService, UserService


def get_ticket_service(db: Session = Depends(get_db)) -> TicketService:
    """Provide a TicketService bound to the current database session."""
    return TicketService(db)


def get_comment_service(db: Session = Depends(get_db)) -> CommentService:
    """Provide a CommentService bound to the current database session."""
    return CommentService(db)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Provide a UserService bound to the current database session."""
    return UserService(db)


def get_required_user_id(
    x_user_id: Annotated[int | None, Header(alias="X-User-Id")] = None,
) -> int:
    """Require the X-User-Id header for endpoints that need the current user.

    Stub auth for assessment scope — there is no session or JWT. The frontend
    sets this header via ``userContext.js``. Required for create, comment, and
    export endpoints that scope data to a user.
    """
    if x_user_id is None:
        raise AppError("X-User-Id header is required")
    return x_user_id
