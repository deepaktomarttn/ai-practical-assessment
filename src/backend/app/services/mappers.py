"""Map ORM entities to API response schemas."""

from app.models import Comment, Ticket, User
from app.schemas import CommentResponse, TicketDetailResponse, TicketSummaryResponse, UserResponse, UserSummary


def to_user_summary(user: User) -> UserSummary:
    """Convert a User ORM instance to a UserSummary schema."""
    return UserSummary.model_validate(user)


def to_user_response(user: User) -> UserResponse:
    """Convert a User ORM instance to a UserResponse schema."""
    return UserResponse.model_validate(user)


def to_comment_response(comment: Comment) -> CommentResponse:
    """Convert a Comment ORM instance to a CommentResponse schema."""
    return CommentResponse(
        id=comment.id,
        ticket_id=comment.ticket_id,
        message=comment.message,
        created_by=to_user_summary(comment.author),
        created_at=comment.created_at,
    )


def to_ticket_summary(ticket: Ticket) -> TicketSummaryResponse:
    """Convert a Ticket ORM instance to a TicketSummaryResponse schema."""
    return TicketSummaryResponse(
        id=ticket.id,
        title=ticket.title,
        priority=ticket.priority,
        status=ticket.status,
        assignee=to_user_summary(ticket.assignee) if ticket.assignee else None,
        created_by=to_user_summary(ticket.creator),
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
    )


def to_ticket_detail(ticket: Ticket) -> TicketDetailResponse:
    """Convert a Ticket ORM instance with relationships to TicketDetailResponse."""
    return TicketDetailResponse(
        id=ticket.id,
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority,
        status=ticket.status,
        assignee=to_user_summary(ticket.assignee) if ticket.assignee else None,
        created_by=to_user_summary(ticket.creator),
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        comments=[to_comment_response(comment) for comment in ticket.comments],
    )
