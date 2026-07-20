"""Persistence layer for comments."""

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Comment
from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository[Comment]):
    """Repository for comment create and read operations."""

    model = Comment

    def __init__(self, db: Session) -> None:
        super().__init__(db)

    def get_by_id_with_author(self, comment_id: int) -> Comment | None:
        """Return a comment with its author loaded."""
        statement = (
            select(Comment)
            .where(Comment.id == comment_id)
            .options(joinedload(Comment.author))
        )
        return self._db.scalar(statement)

    def list_by_ticket_id(self, ticket_id: int) -> list[Comment]:
        """Return all comments for a ticket ordered by creation time."""
        statement = (
            select(Comment)
            .where(Comment.ticket_id == ticket_id)
            .options(joinedload(Comment.author))
            .order_by(Comment.created_at.asc())
        )
        return list(self._db.scalars(statement).unique().all())
