"""Business logic for user operations."""

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models import User
from app.repositories import UserRepository
from app.schemas import UserResponse
from app.services.mappers import to_user_response


class UserService:
    """Service for seeded user lookup and listing."""

    def __init__(self, db: Session) -> None:
        self._db = db
        self._users = UserRepository(db)

    def list_users(self) -> list[UserResponse]:
        """Return all seeded users ordered by name."""
        return [to_user_response(user) for user in self._users.list_ordered_by_name()]

    def require_user(self, user_id: int) -> User:
        """Return a user or raise NotFoundError when the id does not exist."""
        user = self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User with id {user_id} not found")
        return user
