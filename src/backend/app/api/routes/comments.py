"""Comment API routes nested under tickets."""

from fastapi import APIRouter, Depends, status

from app.api.deps import get_comment_service, get_required_user_id
from app.schemas import CommentCreateRequest, CommentResponse
from app.services import CommentService

router = APIRouter()


@router.get(
    "/{ticket_id}/comments",
    response_model=list[CommentResponse],
    response_model_by_alias=True,
)
def list_comments(
    ticket_id: int,
    service: CommentService = Depends(get_comment_service),
) -> list[CommentResponse]:
    """Return all comments for a ticket ordered by creation time."""
    return service.list_comments(ticket_id)


@router.post(
    "/{ticket_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
    response_model_by_alias=True,
)
def add_comment(
    ticket_id: int,
    request: CommentCreateRequest,
    created_by_id: int = Depends(get_required_user_id),
    service: CommentService = Depends(get_comment_service),
) -> CommentResponse:
    """Add a comment to an existing ticket."""
    return service.add_comment(ticket_id, created_by_id, request)
