from app.core.config import settings
from app.db.base import Base
from app.db.database import engine


def init_db() -> None:
    """
    Initialize the database.

    Creates the database file directory (for SQLite) and all tables
    registered on Base.metadata. Entity models are imported so their
    tables are included in metadata.
    """
    import app.models  # noqa: F401

    settings.ensure_database_directory()
    Base.metadata.create_all(bind=engine)
