"""Pydantic schemas for user data."""

from pydantic import EmailStr, Field

from app.models.enums import UserRole
from app.schemas.base import CamelModel


class UserSummary(CamelModel):
    """Compact user representation embedded in ticket and comment responses."""

    id: int
    name: str = Field(min_length=1)
    email: EmailStr
    role: UserRole


class UserResponse(UserSummary):
    """Full user response schema (identical to summary for core scope)."""

    pass
