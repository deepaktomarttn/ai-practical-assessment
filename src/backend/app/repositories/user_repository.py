"""Persistence layer for users."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for user read operations (users are seeded in core scope)."""

    model = User

    def __init__(self, db: Session) -> None:
        super().__init__(db)

    def get_by_email(self, email: str) -> User | None:
        """Return a user by email address."""
        statement = select(User).where(User.email == email)
        return self._db.scalar(statement)

    def list_ordered_by_name(self) -> list[User]:
        """Return all users ordered by name."""
        statement = select(User).order_by(User.name)
        return list(self._db.scalars(statement).all())
