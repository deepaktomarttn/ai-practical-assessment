"""Tests for centralized API exception handling."""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field

from app.api.exception_handlers import register_exception_handlers
from app.api.errors import INTERNAL_SERVER_ERROR_MESSAGE
from app.exceptions import AppError, ConflictError, NotFoundError


@pytest.fixture
def error_app():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/not-found")
    def raise_not_found():
        raise NotFoundError("Ticket with id 1 not found")

    @app.get("/conflict")
    def raise_conflict():
        raise ConflictError("Invalid status transition from 'Open' to 'Resolved'.")

    @app.get("/bad-request")
    def raise_bad_request():
        raise AppError("X-User-Id header is required")

    class SampleBody(BaseModel):
        model_config = ConfigDict(extra="forbid")

        title: str = Field(min_length=1)

    @app.post("/validate")
    def validate_body(body: SampleBody):
        return {"ok": True}

    @app.get("/boom")
    def raise_unexpected():
        raise RuntimeError("unexpected failure")

    return app


@pytest.fixture
def client(error_app):
    with TestClient(error_app, raise_server_exceptions=False) as test_client:
        yield test_client


class TestExceptionHandlers:
    def test_not_found_returns_consistent_body(self, client):
        response = client.get("/not-found")

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 1 not found"}

    def test_conflict_returns_consistent_body(self, client):
        response = client.get("/conflict")

        assert response.status_code == 409
        assert response.json() == {
            "detail": "Invalid status transition from 'Open' to 'Resolved'."
        }

    def test_bad_request_returns_consistent_body(self, client):
        response = client.get("/bad-request")

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}

    def test_validation_error_returns_consistent_body(self, client):
        response = client.post("/validate", json={"title": ""})

        assert response.status_code == 422
        body = response.json()
        assert "detail" in body
        assert isinstance(body["detail"], list)
        assert body["detail"][0]["loc"] == ["body", "title"]
        assert "msg" in body["detail"][0]
        assert "type" in body["detail"][0]

    def test_validation_error_rejects_unknown_fields(self, client):
        response = client.post("/validate", json={"title": "Valid", "extra": "nope"})

        assert response.status_code == 422

    def test_unexpected_error_returns_internal_server_error(self, client, caplog):
        with caplog.at_level(logging.ERROR):
            response = client.get("/boom")

        assert response.status_code == 500
        assert response.json() == {"detail": INTERNAL_SERVER_ERROR_MESSAGE}
        assert "Unhandled exception during GET /boom" in caplog.text
