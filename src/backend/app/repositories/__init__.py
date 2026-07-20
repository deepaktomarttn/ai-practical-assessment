"""Data access layer for ORM entities."""

from app.repositories.base import BaseRepository
from app.repositories.comment_repository import CommentRepository
from app.repositories.ticket_repository import TicketRepository
from app.repositories.ticket_search import TicketSearchCriteria
from app.repositories.user_repository import UserRepository

__all__ = [
    "BaseRepository",
    "CommentRepository",
    "TicketRepository",
    "TicketSearchCriteria",
    "UserRepository",
]
