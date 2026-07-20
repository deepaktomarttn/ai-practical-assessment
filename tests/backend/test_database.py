import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.seed import seed_users
from app.models import User


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = session_factory()
    seed_users(session)
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


def test_tables_created_and_users_seeded(db_session):
    users = db_session.scalars(select(User).order_by(User.id)).all()

    assert len(users) == 3
    assert users[0].name == "Alice Agent"
    assert users[0].email == "alice@example.com"
    assert users[1].role.value == "admin"
    assert users[2].email == "carol@example.com"


def test_seed_users_is_idempotent(db_session):
    seed_users(db_session)

    assert len(db_session.scalars(select(User)).all()) == 3
