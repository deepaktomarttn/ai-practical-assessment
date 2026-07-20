from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

from app.core.config import settings


def _build_connect_args() -> dict:
    if settings.is_sqlite:
        return settings.sqlite_connect_args
    return {}


engine = create_engine(
    settings.resolved_database_url,
    echo=settings.database_echo,
    connect_args=_build_connect_args(),
)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record) -> None:
    """Enable foreign key enforcement for SQLite connections.

    SQLite disables FK checks by default; ORM ``ForeignKey`` declarations alone
    do not enforce ``ondelete`` rules until ``PRAGMA foreign_keys=ON`` runs.
    """
    if settings.is_sqlite:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def check_database_connection() -> bool:
    """Verify the database is reachable."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
