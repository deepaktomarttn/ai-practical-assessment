"""Ticket management API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_required_user_id, get_ticket_service
from app.schemas import (
    TicketCreateRequest,
    TicketDetailResponse,
    TicketListQueryParams,
    TicketStatusUpdateRequest,
    TicketSummaryResponse,
    TicketUpdateRequest,
)
from app.services import TicketService

router = APIRouter()


@router.post(
    "",
    response_model=TicketDetailResponse,
    status_code=status.HTTP_201_CREATED,
    response_model_by_alias=True,
)
def create_ticket(
    request: TicketCreateRequest,
    created_by_id: int = Depends(get_required_user_id),
    service: TicketService = Depends(get_ticket_service),
) -> TicketDetailResponse:
    """Create a new support ticket for the current user."""
    return service.create_ticket(created_by_id, request)


@router.get(
    "",
    response_model=list[TicketSummaryResponse],
    response_model_by_alias=True,
)
def list_tickets(
    params: Annotated[TicketListQueryParams, Query()],
    service: TicketService = Depends(get_ticket_service),
) -> list[TicketSummaryResponse]:
    """List and search tickets with optional filters."""
    return service.search_tickets(params)


# Static paths must be registered before /{ticket_id} or FastAPI treats "export" as an ID.
@router.get("/export")
def export_tickets(
    created_by_id: int = Depends(get_required_user_id),
    service: TicketService = Depends(get_ticket_service),
) -> Response:
    """Export all tickets created by the specified user as a CSV file."""
    csv_content = service.export_csv(created_by_id)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="tickets-export.csv"'},
    )


@router.get(
    "/{ticket_id}",
    response_model=TicketDetailResponse,
    response_model_by_alias=True,
)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
) -> TicketDetailResponse:
    """Return full ticket details including comments."""
    return service.get_ticket(ticket_id)


@router.patch(
    "/{ticket_id}",
    response_model=TicketDetailResponse,
    response_model_by_alias=True,
)
def update_ticket(
    ticket_id: int,
    request: TicketUpdateRequest,
    service: TicketService = Depends(get_ticket_service),
) -> TicketDetailResponse:
    """Update one or more ticket fields (excluding status)."""
    return service.update_ticket(ticket_id, request)


@router.patch(
    "/{ticket_id}/status",
    response_model=TicketDetailResponse,
    response_model_by_alias=True,
)
def update_ticket_status(
    ticket_id: int,
    request: TicketStatusUpdateRequest,
    service: TicketService = Depends(get_ticket_service),
) -> TicketDetailResponse:
    """Transition a ticket to a new status via the enforced state machine."""
    return service.update_status(ticket_id, request)
