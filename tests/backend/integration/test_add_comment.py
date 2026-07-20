"""Integration tests for POST /api/v1/tickets/{id}/comments."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from helpers import count_comments_for_ticket, create_ticket_via_api, user_header


class TestAddComment:
    def test_add_comment_returns_201_and_persists(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, bob = users
        ticket = create_ticket_via_api(client, alice, title="Needs comment")

        response = client.post(
            f"/api/v1/tickets/{ticket['id']}/comments",
            headers=user_header(bob),
            json={"message": "Investigating the issue now."},
        )

        assert response.status_code == 201
        body = response.json()
        assert body["message"] == "Investigating the issue now."
        assert body["ticketId"] == ticket["id"]
        assert body["createdBy"]["id"] == bob.id
        assert body["createdBy"]["name"] == "Bob Admin"
        assert "createdAt" in body

        assert count_comments_for_ticket(db_session, ticket["id"]) == 1

        detail = client.get(f"/api/v1/tickets/{ticket['id']}")
        assert detail.status_code == 200
        assert detail.json()["comments"][0]["message"] == "Investigating the issue now."

    def test_add_comment_missing_header_returns_400(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, _ = users
        ticket = create_ticket_via_api(client, alice)

        response = client.post(
            f"/api/v1/tickets/{ticket['id']}/comments",
            json={"message": "No header"},
        )

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}
        assert count_comments_for_ticket(db_session, ticket["id"]) == 0

    def test_add_comment_ticket_not_found_returns_404(self, client: TestClient, users):
        _, bob = users

        response = client.post(
            "/api/v1/tickets/999/comments",
            headers=user_header(bob),
            json={"message": "Orphan comment"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_add_comment_user_not_found_returns_404(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, _ = users
        ticket = create_ticket_via_api(client, alice)

        response = client.post(
            f"/api/v1/tickets/{ticket['id']}/comments",
            headers=user_header(999),
            json={"message": "Unknown author"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}
        assert count_comments_for_ticket(db_session, ticket["id"]) == 0

    def test_add_comment_rejects_empty_message(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, bob = users
        ticket = create_ticket_via_api(client, alice)

        response = client.post(
            f"/api/v1/tickets/{ticket['id']}/comments",
            headers=user_header(bob),
            json={"message": "   "},
        )

        assert response.status_code == 422
        assert count_comments_for_ticket(db_session, ticket["id"]) == 0

    def test_add_comment_rejects_missing_message(
        self,
        client: TestClient,
        users,
    ):
        alice, bob = users
        ticket = create_ticket_via_api(client, alice)

        response = client.post(
            f"/api/v1/tickets/{ticket['id']}/comments",
            headers=user_header(bob),
            json={},
        )

        assert response.status_code == 422
