"""Tests for user API routes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import User, UserRole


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
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


class TestListUsers:
    def test_list_users_returns_200(self, client, db_session):
        response = client.get("/api/v1/users")

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 2
        assert body[0]["name"] == "Alice Agent"
        assert body[1]["name"] == "Bob Admin"
        assert body[0]["email"] == "alice@example.com"
        assert body[0]["role"] == "agent"

    def test_list_users_ordered_by_name(self, client, db_session):
        carol = User(name="Carol Agent", email="carol@example.com", role=UserRole.AGENT)
        db_session.add(carol)
        db_session.commit()

        response = client.get("/api/v1/users")

        assert response.status_code == 200
        names = [user["name"] for user in response.json()]
        assert names == ["Alice Agent", "Bob Admin", "Carol Agent"]
