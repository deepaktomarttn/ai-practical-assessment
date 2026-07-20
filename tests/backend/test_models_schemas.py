"""Tests for ORM models and Pydantic schemas."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError
from sqlalchemy import inspect, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import Comment, Ticket, TicketPriority, TicketStatus, User, UserRole
from app.schemas import (
    CommentCreateRequest,
    CommentResponse,
    TicketCreateRequest,
    TicketDetailResponse,
    TicketStatusUpdateRequest,
    TicketSummaryResponse,
    TicketUpdateRequest,
    UserSummary,
)


@pytest.fixture
def db_session():
    from sqlalchemy import create_engine, event
    from sqlalchemy.engine import Engine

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

    user = User(name="Alice Agent", email="alice@example.com", role=UserRole.AGENT)
    session.add(user)
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


def test_models_register_all_tables():
    assert set(Base.metadata.tables.keys()) == {"users", "tickets", "comments"}


def test_ticket_relationships(db_session):
    creator = db_session.scalar(select(User).where(User.email == "alice@example.com"))
    ticket = Ticket(
        title="Login issue",
        description="Cannot log in",
        priority=TicketPriority.HIGH,
        status=TicketStatus.OPEN,
        created_by_id=creator.id,
    )
    db_session.add(ticket)
    db_session.commit()

    comment = Comment(
        ticket_id=ticket.id,
        message="Investigating",
        created_by_id=creator.id,
    )
    db_session.add(comment)
    db_session.commit()

    db_session.refresh(ticket)
    assert ticket.creator.email == "alice@example.com"
    assert len(ticket.comments) == 1
    assert ticket.comments[0].author.name == "Alice Agent"


def test_ticket_create_request_validation():
    request = TicketCreateRequest(
        title="  Valid title  ",
        description="Details",
        priority=TicketPriority.HIGH,
        assignedToId=None,
    )
    assert request.title == "Valid title"
    assert request.assigned_to_id is None


def test_ticket_create_request_rejects_empty_title():
    with pytest.raises(ValidationError):
        TicketCreateRequest(title="   ", description="Details", priority=TicketPriority.LOW)


def test_ticket_update_request_requires_one_field():
    with pytest.raises(ValidationError):
        TicketUpdateRequest()


def test_comment_create_request_strips_message():
    request = CommentCreateRequest(message="  Hello  ")
    assert request.message == "Hello"


def test_user_summary_schema():
    summary = UserSummary(
        id=1,
        name="Alice",
        email="alice@example.com",
        role=UserRole.AGENT,
    )
    assert summary.model_dump(by_alias=True)["role"] == "agent"


def test_ticket_summary_response_serializes_camel_case():
    now = datetime.now(timezone.utc)
    creator = UserSummary(id=1, name="Alice", email="alice@example.com", role=UserRole.AGENT)
    response = TicketSummaryResponse(
        id=5,
        title="Bug",
        priority=TicketPriority.HIGH,
        status=TicketStatus.OPEN,
        assignee=None,
        created_by=creator,
        created_at=now,
        updated_at=now,
    )
    data = response.model_dump(by_alias=True)
    assert data["createdBy"]["email"] == "alice@example.com"
    assert data["assignee"] is None


def test_ticket_detail_response_includes_comments():
    now = datetime.now(timezone.utc)
    creator = UserSummary(id=1, name="Alice", email="alice@example.com", role=UserRole.AGENT)
    comment = CommentResponse(
        id=10,
        ticket_id=5,
        message="Note",
        created_by=creator,
        created_at=now,
    )
    detail = TicketDetailResponse(
        id=5,
        title="Bug",
        description="Details",
        priority=TicketPriority.HIGH,
        status=TicketStatus.OPEN,
        assignee=None,
        created_by=creator,
        created_at=now,
        updated_at=now,
        comments=[comment],
    )
    assert len(detail.comments) == 1


def test_status_update_request_accepts_enum():
    request = TicketStatusUpdateRequest(status=TicketStatus.IN_PROGRESS)
    assert request.status == TicketStatus.IN_PROGRESS
