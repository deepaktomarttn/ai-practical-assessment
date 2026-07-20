"""SQLAlchemy column helpers."""

import enum

from sqlalchemy import Enum as SAEnum


def enum_values(enum_class: type[enum.Enum]) -> list[str]:
    return [member.value for member in enum_class]


def enum_column(enum_class: type[enum.Enum], **kwargs):
    """Create a SQLite-friendly enum column that stores enum values, not names."""
    return SAEnum(
        enum_class,
        native_enum=False,
        values_callable=enum_values,
        **kwargs,
    )
