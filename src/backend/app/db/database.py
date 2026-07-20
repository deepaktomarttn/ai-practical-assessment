from sqlalchemy import create_engine, event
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
    if settings.is_sqlite:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
