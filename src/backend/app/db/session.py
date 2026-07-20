from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.db.database import engine

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create database tables. Imports models so metadata is registered."""
    from app.core.config import settings

    import app.models  # noqa: F401

    settings.ensure_database_directory()
    Base.metadata.create_all(bind=engine)
