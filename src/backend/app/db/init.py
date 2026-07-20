from app.core.config import settings
from app.db.base import Base
from app.db.database import engine


def init_db() -> None:
    """
    Initialize the database.

    Creates the database file directory (for SQLite) and all tables
    registered on Base.metadata. Import entity models before calling
    this function so their tables are included.
    """
    settings.ensure_database_directory()
    Base.metadata.create_all(bind=engine)
