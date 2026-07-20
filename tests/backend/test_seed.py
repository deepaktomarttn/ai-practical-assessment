"""Tests for database seed scripts."""

import json
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.seed import (
    load_seed_file,
    run_seed,
    seed_comments,
    seed_tickets,
    seed_users,
)
from app.models import Comment, Ticket, User


@pytest.fixture
def db_session(monkeypatch):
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

    monkeypatch.setattr("app.db.seed.SessionLocal", session_factory)
    monkeypatch.setattr("app.db.seed.init_db", lambda: None)

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def seeds_dir(tmp_path: Path) -> Path:
    source_dir = Path(__file__).resolve().parents[2] / "database" / "seeds"
    for filename in ("users.json", "tickets.json", "comments.json"):
        (tmp_path / filename).write_text((source_dir / filename).read_text(encoding="utf-8"))
    return tmp_path


def test_load_seed_file(seeds_dir):
    users = load_seed_file(seeds_dir / "users.json")
    assert len(users) == 3
    assert users[0]["email"] == "alice@example.com"


def test_run_seed_creates_records(db_session, seeds_dir):
    result = run_seed(seeds_dir, initialize=False)

    assert result.users.created == 3
    assert result.tickets.created == 6
    assert result.comments.created == 6
    assert db_session.scalar(select(func.count()).select_from(User)) == 3
    assert db_session.scalar(select(func.count()).select_from(Ticket)) == 6
    assert db_session.scalar(select(func.count()).select_from(Comment)) == 6


def test_run_seed_is_idempotent(db_session, seeds_dir):
    first = run_seed(seeds_dir, initialize=False)
    second = run_seed(seeds_dir, initialize=False)

    assert first.users.created == 3
    assert first.tickets.created == 6
    assert first.comments.created == 6

    assert second.users.created == 0
    assert second.users.skipped == 3
    assert second.tickets.created == 0
    assert second.tickets.skipped == 6
    assert second.comments.created == 0
    assert second.comments.skipped == 6

    assert db_session.scalar(select(func.count()).select_from(User)) == 3
    assert db_session.scalar(select(func.count()).select_from(Ticket)) == 6
    assert db_session.scalar(select(func.count()).select_from(Comment)) == 6


def test_seed_users_skips_existing_email(db_session, seeds_dir):
    users_data = json.loads((seeds_dir / "users.json").read_text(encoding="utf-8"))

    first, _ = seed_users(db_session, users_data[:1])
    second, counts = seed_users(db_session, users_data)

    assert len(first) == 1
    assert len(second) == 3
    assert counts.created == 2
    assert counts.skipped == 1


def test_seed_tickets_and_comments_link_to_users(db_session, seeds_dir):
    users_data = load_seed_file(seeds_dir / "users.json")
    tickets_data = load_seed_file(seeds_dir / "tickets.json")
    comments_data = load_seed_file(seeds_dir / "comments.json")

    users_by_email, _ = seed_users(db_session, users_data)
    tickets_by_key, _ = seed_tickets(db_session, tickets_data, users_by_email)
    seed_comments(db_session, comments_data, tickets_by_key, users_by_email)

    ticket = db_session.scalar(
        select(Ticket).where(Ticket.title == "Login page not loading")
    )
    assert ticket is not None
    assert ticket.assignee.email == "bob@example.com"
    assert ticket.creator.email == "alice@example.com"
    assert len(ticket.comments) == 2
