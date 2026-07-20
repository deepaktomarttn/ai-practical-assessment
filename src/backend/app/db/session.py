from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.base import Base

connect_args = {"check_same_thread": False} if settings.resolve_database_url().startswith("sqlite") else {}

engine = create_engine(
    settings.resolve_database_url(),
    connect_args=connect_args,
)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record) -> None:
    if settings.resolve_database_url().startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_sqlite_directory() -> None:
    url = settings.resolve_database_url()
    if not url.startswith("sqlite:///"):
        return

    db_path = url.replace("sqlite:///", "", 1)
    if db_path == ":memory:":
        return

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    """Create database tables. Imports models so metadata is registered."""
    import app.models  # noqa: F401

    _ensure_sqlite_directory()
    Base.metadata.create_all(bind=engine)
