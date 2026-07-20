"""Shared fixtures for FastAPI integration tests."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Ticket, TicketPriority, TicketStatus, User, UserRole

sys.path.insert(0, str(Path(__file__).resolve().parent))

from helpers import seed_sample_tickets


@pytest.fixture
def db_session() -> Session:
    """In-memory SQLite session with foreign keys enabled."""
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

    session.add_all(
        [
            User(name="Alice Agent", email="alice@example.com", role=UserRole.AGENT),
            User(name="Bob Admin", email="bob@example.com", role=UserRole.ADMIN),
        ]
    )
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def users(db_session: Session) -> tuple[User, User]:
    alice = db_session.scalar(select(User).where(User.email == "alice@example.com"))
    bob = db_session.scalar(select(User).where(User.email == "bob@example.com"))
    return alice, bob


@pytest.fixture
def client(db_session: Session) -> TestClient:
    """FastAPI TestClient with the test database injected via dependency override."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_tickets(db_session: Session, users: tuple[User, User]) -> list[Ticket]:
    """Three tickets with varied filters for search integration tests."""
    alice, bob = users
    return seed_sample_tickets(db_session, alice, bob)
