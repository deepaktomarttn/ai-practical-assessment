"""User API routes."""

from fastapi import APIRouter, Depends

from app.api.deps import get_user_service
from app.schemas import UserResponse
from app.services import UserService

router = APIRouter()


@router.get(
    "",
    response_model=list[UserResponse],
    response_model_by_alias=True,
)
def list_users(
    service: UserService = Depends(get_user_service),
) -> list[UserResponse]:
    """Return all seeded users for assignee dropdowns and user selection."""
    return service.list_users()
