from fastapi import APIRouter

from app.api.routes import health, tickets

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
