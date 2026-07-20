"""Business logic for comment operations."""

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models import Comment
from app.repositories import CommentRepository, TicketRepository
from app.schemas import CommentCreateRequest, CommentResponse
from app.services.mappers import to_comment_response
from app.services.user_service import UserService


class CommentService:
    """Service for adding comments to tickets."""

    def __init__(self, db: Session) -> None:
        self._db = db
        self._comments = CommentRepository(db)
        self._tickets = TicketRepository(db)
        self._users = UserService(db)

    def list_comments(self, ticket_id: int) -> list[CommentResponse]:
        """Return all comments for a ticket ordered by creation time."""
        if not self._tickets.exists(ticket_id):
            raise NotFoundError(f"Ticket with id {ticket_id} not found")

        comments = self._comments.list_by_ticket_id(ticket_id)
        return [to_comment_response(comment) for comment in comments]

    def add_comment(
        self,
        ticket_id: int,
        created_by_id: int,
        request: CommentCreateRequest,
    ) -> CommentResponse:
        """Add a comment to an existing ticket."""
        self._users.require_user(created_by_id)
        if not self._tickets.exists(ticket_id):
            raise NotFoundError(f"Ticket with id {ticket_id} not found")

        comment = self._comments.add(
            Comment(
                ticket_id=ticket_id,
                message=request.message,
                created_by_id=created_by_id,
            )
        )
        self._db.commit()

        loaded = self._comments.get_by_id_with_author(comment.id)
        return to_comment_response(loaded)
