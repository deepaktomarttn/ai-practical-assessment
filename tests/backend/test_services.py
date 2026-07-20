"""Tests for service layer."""

import csv
import io

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.exceptions import ConflictError, NotFoundError
from app.models import TicketPriority, TicketStatus, User, UserRole
from app.repositories import TicketRepository
from app.schemas import (
    CommentCreateRequest,
    TicketCreateRequest,
    TicketStatusUpdateRequest,
    TicketUpdateRequest,
)
from app.services import CommentService, TicketService, UserService


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(Engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = session_factory()

    alice = User(name="Alice Agent", email="alice@example.com", role=UserRole.AGENT)
    bob = User(name="Bob Admin", email="bob@example.com", role=UserRole.ADMIN)
    session.add_all([alice, bob])
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def users(db_session):
    alice = db_session.scalar(select(User).where(User.email == "alice@example.com"))
    bob = db_session.scalar(select(User).where(User.email == "bob@example.com"))
    return alice, bob


class TestUserService:
    def test_list_users(self, db_session):
        service = UserService(db_session)
        users = service.list_users()
        assert [user.name for user in users] == ["Alice Agent", "Bob Admin"]

    def test_require_user_raises_for_missing(self, db_session):
        service = UserService(db_session)
        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            service.require_user(999)


class TestTicketService:
    def test_create_ticket(self, db_session, users):
        alice, bob = users
        service = TicketService(db_session)

        ticket = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Login issue",
                description="Cannot log in",
                priority=TicketPriority.HIGH,
                assigned_to_id=bob.id,
            ),
        )

        assert ticket.title == "Login issue"
        assert ticket.status == TicketStatus.OPEN
        assert ticket.assignee.id == bob.id
        assert ticket.created_by.id == alice.id
        assert ticket.comments == []

    def test_create_ticket_rejects_unknown_assignee(self, db_session, users):
        alice, _ = users
        service = TicketService(db_session)

        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            service.create_ticket(
                alice.id,
                TicketCreateRequest(
                    title="Login issue",
                    description="Cannot log in",
                    priority=TicketPriority.HIGH,
                    assigned_to_id=999,
                ),
            )

    def test_list_and_get_ticket(self, db_session, users):
        alice, _ = users
        service = TicketService(db_session)
        created = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Printer offline",
                description="Office printer down",
                priority=TicketPriority.LOW,
            ),
        )

        summaries = service.list_tickets(q="printer")
        assert len(summaries) == 1
        assert summaries[0].id == created.id

        detail = service.get_ticket(created.id)
        assert detail.description == "Office printer down"

    def test_get_ticket_not_found(self, db_session):
        service = TicketService(db_session)
        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            service.get_ticket(999)

    def test_update_ticket_fields(self, db_session, users):
        alice, bob = users
        service = TicketService(db_session)
        ticket = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Original",
                description="Original description",
                priority=TicketPriority.MEDIUM,
            ),
        )

        updated = service.update_ticket(
            ticket.id,
            TicketUpdateRequest(
                title="Updated",
                priority=TicketPriority.CRITICAL,
                assigned_to_id=bob.id,
            ),
        )

        assert updated.title == "Updated"
        assert updated.priority == TicketPriority.CRITICAL
        assert updated.assignee.id == bob.id

    def test_update_ticket_unassign(self, db_session, users):
        alice, bob = users
        service = TicketService(db_session)
        ticket = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Assigned",
                description="Has assignee",
                priority=TicketPriority.LOW,
                assigned_to_id=bob.id,
            ),
        )

        updated = service.update_ticket(ticket.id, TicketUpdateRequest(assigned_to_id=None))
        assert updated.assignee is None

    def test_valid_status_transitions(self, db_session, users):
        alice, _ = users
        service = TicketService(db_session)
        ticket = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Lifecycle",
                description="Status flow",
                priority=TicketPriority.MEDIUM,
            ),
        )

        in_progress = service.update_status(
            ticket.id,
            TicketStatusUpdateRequest(status=TicketStatus.IN_PROGRESS),
        )
        assert in_progress.status == TicketStatus.IN_PROGRESS

        resolved = service.update_status(
            ticket.id,
            TicketStatusUpdateRequest(status=TicketStatus.RESOLVED),
        )
        assert resolved.status == TicketStatus.RESOLVED

        closed = service.update_status(
            ticket.id,
            TicketStatusUpdateRequest(status=TicketStatus.CLOSED),
        )
        assert closed.status == TicketStatus.CLOSED

    def test_invalid_status_transition_raises_conflict(self, db_session, users):
        alice, _ = users
        service = TicketService(db_session)
        ticket = service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Open ticket",
                description="Cannot skip to resolved",
                priority=TicketPriority.HIGH,
            ),
        )

        with pytest.raises(
            ConflictError,
            match="Invalid status transition from 'Open' to 'Resolved'.",
        ):
            service.update_status(
                ticket.id,
                TicketStatusUpdateRequest(status=TicketStatus.RESOLVED),
            )

    def test_terminal_status_rejects_transitions(self, db_session, users):
        alice, _ = users
        ticket_repo = TicketRepository(db_session)
        from app.models import Ticket

        ticket = ticket_repo.add(
            Ticket(
                title="Closed ticket",
                description="Already closed",
                priority=TicketPriority.LOW,
                status=TicketStatus.CLOSED,
                created_by_id=alice.id,
            )
        )
        db_session.commit()

        service = TicketService(db_session)
        with pytest.raises(
            ConflictError,
            match="Invalid status transition from 'Closed' to 'Open'.",
        ):
            service.update_status(
                ticket.id,
                TicketStatusUpdateRequest(status=TicketStatus.OPEN),
            )

    def test_export_csv_only_includes_creator_tickets(self, db_session, users):
        alice, bob = users
        service = TicketService(db_session)

        service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Alice ticket",
                description="Created by Alice",
                priority=TicketPriority.HIGH,
                assigned_to_id=bob.id,
            ),
        )
        service.create_ticket(
            bob.id,
            TicketCreateRequest(
                title="Bob ticket",
                description="Created by Bob",
                priority=TicketPriority.LOW,
            ),
        )

        csv_content = service.export_csv(alice.id)
        rows = list(csv.DictReader(io.StringIO(csv_content)))

        assert len(rows) == 1
        assert rows[0]["Title"] == "Alice ticket"
        assert rows[0]["Assigned User"] == "Bob Admin"
        assert rows[0]["Priority"] == "High"
        assert rows[0]["Status"] == "Open"
        assert rows[0]["Created Date"].endswith("Z")
        assert rows[0]["Updated Date"].endswith("Z")


class TestCommentService:
    def test_add_comment(self, db_session, users):
        alice, bob = users
        ticket_service = TicketService(db_session)
        ticket = ticket_service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Needs comment",
                description="Detail page ticket",
                priority=TicketPriority.MEDIUM,
            ),
        )

        comment_service = CommentService(db_session)
        comment = comment_service.add_comment(
            ticket.id,
            bob.id,
            CommentCreateRequest(message="Looking into it"),
        )

        assert comment.ticket_id == ticket.id
        assert comment.message == "Looking into it"
        assert comment.created_by.id == bob.id

        detail = ticket_service.get_ticket(ticket.id)
        assert len(detail.comments) == 1
        assert detail.comments[0].message == "Looking into it"

    def test_add_comment_ticket_not_found(self, db_session, users):
        alice, _ = users
        service = CommentService(db_session)

        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            service.add_comment(
                999,
                alice.id,
                CommentCreateRequest(message="Orphan comment"),
            )

    def test_add_comment_user_not_found(self, db_session, users):
        alice, _ = users
        ticket_service = TicketService(db_session)
        ticket = ticket_service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Ticket",
                description="For comment test",
                priority=TicketPriority.LOW,
            ),
        )

        service = CommentService(db_session)
        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            service.add_comment(
                ticket.id,
                999,
                CommentCreateRequest(message="Unknown author"),
            )

    def test_list_comments_returns_ordered_comments(self, db_session, users):
        alice, bob = users
        ticket_service = TicketService(db_session)
        ticket = ticket_service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Ticket",
                description="For list test",
                priority=TicketPriority.MEDIUM,
            ),
        )

        comment_service = CommentService(db_session)
        comment_service.add_comment(
            ticket.id,
            bob.id,
            CommentCreateRequest(message="First"),
        )
        comment_service.add_comment(
            ticket.id,
            alice.id,
            CommentCreateRequest(message="Second"),
        )

        comments = comment_service.list_comments(ticket.id)
        assert len(comments) == 2
        assert comments[0].message == "First"
        assert comments[1].message == "Second"

    def test_list_comments_ticket_not_found(self, db_session):
        service = CommentService(db_session)
        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            service.list_comments(999)
