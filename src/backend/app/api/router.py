from fastapi import APIRouter

from app.api.routes import comments, health, tickets, users

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
# Comments are nested under /tickets/{id}/comments, not a top-level /comments router.
api_router.include_router(comments.router, prefix="/tickets", tags=["comments"])
