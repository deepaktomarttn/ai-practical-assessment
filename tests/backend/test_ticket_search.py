"""Tests for composable ticket search filters."""

from datetime import datetime

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import Ticket, TicketPriority, TicketStatus, User, UserRole
from app.repositories import TicketRepository, TicketSearchCriteria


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
        yield session, alice, bob
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_tickets(db_session):
    session, alice, bob = db_session
    tickets = [
        Ticket(
            title="Login page error",
            description="Users cannot log in",
            priority=TicketPriority.HIGH,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        ),
        Ticket(
            title="Printer offline",
            description="Office printer not responding",
            priority=TicketPriority.LOW,
            status=TicketStatus.CLOSED,
            created_by_id=bob.id,
        ),
        Ticket(
            title="Email delivery delay",
            description="Login notifications delayed",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.IN_PROGRESS,
            created_by_id=alice.id,
        ),
    ]
    session.add_all(tickets)
    session.commit()
    return tickets


@pytest.fixture
def dated_tickets(db_session):
    session, alice, bob = db_session
    tickets = [
        Ticket(
            title="Old ticket",
            description="Created in January",
            priority=TicketPriority.LOW,
            status=TicketStatus.CLOSED,
            created_by_id=alice.id,
            created_at=datetime(2026, 1, 15, 10, 0, 0),
            updated_at=datetime(2026, 1, 15, 10, 0, 0),
        ),
        Ticket(
            title="Mid ticket",
            description="Created in March",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            created_by_id=bob.id,
            created_at=datetime(2026, 3, 10, 14, 30, 0),
            updated_at=datetime(2026, 3, 10, 14, 30, 0),
        ),
        Ticket(
            title="Recent ticket",
            description="Created in July",
            priority=TicketPriority.HIGH,
            status=TicketStatus.IN_PROGRESS,
            created_by_id=alice.id,
            created_at=datetime(2026, 7, 20, 9, 15, 0),
            updated_at=datetime(2026, 7, 20, 9, 15, 0),
        ),
    ]
    session.add_all(tickets)
    session.commit()
    return tickets


class TestTicketSearch:
    def test_filter_by_title(self, db_session, sample_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(title="login"))

        assert len(results) == 1
        assert results[0].title == "Login page error"

    def test_filter_by_priority(self, db_session, sample_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(priority=TicketPriority.LOW))

        assert len(results) == 1
        assert results[0].title == "Printer offline"

    def test_filter_by_status(self, db_session, sample_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(status=TicketStatus.IN_PROGRESS))

        assert len(results) == 1
        assert results[0].title == "Email delivery delay"

    def test_filter_by_assigned_user(self, db_session, sample_tickets):
        session, _, bob = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(assigned_to_id=bob.id))

        assert len(results) == 1
        assert results[0].title == "Login page error"

    def test_filter_by_created_user(self, db_session, sample_tickets):
        session, alice, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(created_by_id=alice.id))

        assert len(results) == 2
        titles = {ticket.title for ticket in results}
        assert titles == {"Login page error", "Email delivery delay"}

    def test_combined_filters_use_and_logic(self, db_session, sample_tickets):
        session, alice, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(
            TicketSearchCriteria(
                title="login",
                priority=TicketPriority.HIGH,
                status=TicketStatus.OPEN,
                created_by_id=alice.id,
            )
        )

        assert len(results) == 1
        assert results[0].title == "Login page error"

    def test_combined_filters_return_empty_when_no_match(self, db_session, sample_tickets):
        session, alice, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(
            TicketSearchCriteria(
                title="login",
                priority=TicketPriority.LOW,
                created_by_id=alice.id,
            )
        )

        assert results == []

    def test_title_filter_does_not_match_description_only(self, db_session, sample_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(title="notifications"))

        assert results == []

    def test_keyword_search_still_matches_description(self, db_session, sample_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(TicketSearchCriteria(q="notifications"))

        assert len(results) == 1
        assert results[0].title == "Email delivery delay"

    def test_filter_by_created_from(self, db_session, dated_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(
            TicketSearchCriteria(created_from=datetime(2026, 3, 1).date()),
        )

        assert len(results) == 2
        titles = {ticket.title for ticket in results}
        assert titles == {"Mid ticket", "Recent ticket"}

    def test_filter_by_created_to(self, db_session, dated_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(
            TicketSearchCriteria(created_to=datetime(2026, 3, 10).date()),
        )

        assert len(results) == 2
        titles = {ticket.title for ticket in results}
        assert titles == {"Old ticket", "Mid ticket"}

    def test_filter_by_created_date_range(self, db_session, dated_tickets):
        session, _, _ = db_session
        repo = TicketRepository(session)

        results = repo.list_with_summary(
            TicketSearchCriteria(
                created_from=datetime(2026, 3, 1).date(),
                created_to=datetime(2026, 3, 10).date(),
            ),
        )

        assert len(results) == 1
        assert results[0].title == "Mid ticket"
