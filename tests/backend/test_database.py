import pytest
from sqlalchemy import inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.database import check_database_connection, engine
from app.db.init import init_db
from app.db.session import SessionLocal, get_db


@pytest.fixture
def memory_engine():
    from sqlalchemy import create_engine, event
    from sqlalchemy.engine import Engine

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(Engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    Base.metadata.drop_all(bind=test_engine)


def test_engine_connects():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1")).scalar_one()
        assert result == 1


def test_check_database_connection():
    assert check_database_connection() is True


def test_session_local_opens_and_closes(memory_engine):
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=memory_engine)
    session = session_factory()
    try:
        assert session.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        session.close()


def test_get_db_dependency_yields_session(memory_engine, monkeypatch):
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=memory_engine)
    monkeypatch.setattr("app.db.session.SessionLocal", session_factory)

    generator = get_db()
    session = next(generator)
    assert session.execute(text("SELECT 1")).scalar_one() == 1

    with pytest.raises(StopIteration):
        next(generator)


def test_models_register_all_tables():
    import app.models  # noqa: F401

    assert set(Base.metadata.tables.keys()) == {"users", "tickets", "comments"}


def test_init_db_creates_entity_tables(tmp_path, monkeypatch):
    from sqlalchemy import create_engine, inspect

    from app.core.config import Settings, get_settings
    from app.db.init import init_db

    db_file = tmp_path / "init_test.db"
    get_settings.cache_clear()
    test_settings = Settings(_env_file=None, database_url=f"sqlite:///{db_file}")

    test_engine = create_engine(
        test_settings.resolved_database_url,
        connect_args=test_settings.sqlite_connect_args,
    )
    monkeypatch.setattr("app.db.init.engine", test_engine)
    monkeypatch.setattr("app.db.init.settings", test_settings)

    init_db()

    inspector = inspect(test_engine)
    assert set(inspector.get_table_names()) == {"comments", "tickets", "users"}

    get_settings.cache_clear()
