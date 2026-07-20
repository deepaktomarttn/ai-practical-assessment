"""Shared repository utilities."""

from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Generic repository providing common persistence operations."""

    model: type[ModelT]

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, entity_id: int) -> ModelT | None:
        """Return a single entity by primary key."""
        return self._db.get(self.model, entity_id)

    def list_all(self) -> list[ModelT]:
        """Return all entities for the model."""
        return list(self._db.scalars(select(self.model)).all())

    def add(self, entity: ModelT) -> ModelT:
        """Persist a new entity and flush to assign generated values."""
        self._db.add(entity)
        self._db.flush()
        self._db.refresh(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        """Remove an entity from the current session."""
        self._db.delete(entity)
        self._db.flush()

    def exists(self, entity_id: int) -> bool:
        """Return True when an entity with the given id exists."""
        return self.get_by_id(entity_id) is not None
