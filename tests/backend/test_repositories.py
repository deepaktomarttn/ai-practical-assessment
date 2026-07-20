"""Tests for repository layer."""

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import Comment, Ticket, TicketPriority, TicketStatus, User, UserRole
from app.repositories import (
    CommentRepository,
    TicketRepository,
    TicketSearchCriteria,
    UserRepository,
)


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


@pytest.fixture
def sample_tickets(db_session, users):
    alice, bob = users
    ticket_repo = TicketRepository(db_session)

    open_ticket = ticket_repo.add(
        Ticket(
            title="Login page error",
            description="Users cannot log in",
            priority=TicketPriority.HIGH,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        )
    )
    closed_ticket = ticket_repo.add(
        Ticket(
            title="Printer offline",
            description="Office printer not responding",
            priority=TicketPriority.LOW,
            status=TicketStatus.CLOSED,
            created_by_id=bob.id,
        )
    )
    db_session.commit()
    return open_ticket, closed_ticket


class TestUserRepository:
    def test_get_by_id_and_exists(self, db_session, users):
        repo = UserRepository(db_session)
        alice, _ = users

        assert repo.exists(alice.id) is True
        assert repo.get_by_id(alice.id).email == "alice@example.com"
        assert repo.get_by_id(999) is None

    def test_get_by_email(self, db_session, users):
        repo = UserRepository(db_session)
        _, bob = users

        assert repo.get_by_email("bob@example.com").name == "Bob Admin"

    def test_list_ordered_by_name(self, db_session):
        repo = UserRepository(db_session)
        names = [user.name for user in repo.list_ordered_by_name()]
        assert names == ["Alice Agent", "Bob Admin"]


class TestTicketRepository:
    def test_get_by_id_with_details(self, db_session, sample_tickets, users):
        repo = TicketRepository(db_session)
        ticket, _ = sample_tickets
        alice, bob = users

        comment_repo = CommentRepository(db_session)
        comment_repo.add(
            Comment(ticket_id=ticket.id, message="Looking into it", created_by_id=bob.id)
        )
        db_session.commit()

        loaded = repo.get_by_id_with_details(ticket.id)
        assert loaded.title == "Login page error"
        assert loaded.assignee.email == bob.email
        assert loaded.creator.email == alice.email
        assert len(loaded.comments) == 1
        assert loaded.comments[0].author.name == "Bob Admin"

    def test_search_by_keyword(self, db_session, sample_tickets):
        repo = TicketRepository(db_session)
        results = repo.list_with_summary(TicketSearchCriteria(q="login"))
        assert len(results) == 1
        assert results[0].title == "Login page error"

    def test_search_by_status_and_priority(self, db_session, sample_tickets):
        repo = TicketRepository(db_session)
        results = repo.list_with_summary(
            TicketSearchCriteria(status=TicketStatus.CLOSED, priority=TicketPriority.LOW)
        )
        assert len(results) == 1
        assert results[0].title == "Printer offline"

    def test_search_unassigned(self, db_session, sample_tickets):
        repo = TicketRepository(db_session)
        results = repo.list_with_summary(TicketSearchCriteria(unassigned=True))
        assert len(results) == 1
        assert results[0].assigned_to_id is None

    def test_search_by_created_by(self, db_session, sample_tickets, users):
        repo = TicketRepository(db_session)
        alice, _ = users
        results = repo.list_by_created_by(alice.id)
        assert len(results) == 1
        assert results[0].created_by_id == alice.id

    def test_search_by_assignee(self, db_session, sample_tickets, users):
        repo = TicketRepository(db_session)
        _, bob = users
        results = repo.list_with_summary(TicketSearchCriteria(assigned_to_id=bob.id))
        assert len(results) == 1
        assert results[0].assigned_to_id == bob.id


class TestCommentRepository:
    def test_add_and_list_by_ticket(self, db_session, sample_tickets, users):
        repo = CommentRepository(db_session)
        ticket, _ = sample_tickets
        _, bob = users

        comment = repo.add(
            Comment(ticket_id=ticket.id, message="First comment", created_by_id=bob.id)
        )
        db_session.commit()

        comments = repo.list_by_ticket_id(ticket.id)
        assert len(comments) == 1
        assert comments[0].id == comment.id
        assert comments[0].author.email == "bob@example.com"

    def test_get_by_id_with_author(self, db_session, sample_tickets, users):
        repo = CommentRepository(db_session)
        ticket, _ = sample_tickets
        alice, _ = users

        comment = repo.add(
            Comment(ticket_id=ticket.id, message="Note", created_by_id=alice.id)
        )
        db_session.commit()

        loaded = repo.get_by_id_with_author(comment.id)
        assert loaded.message == "Note"
        assert loaded.author.name == "Alice Agent"
