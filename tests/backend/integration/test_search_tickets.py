"""Integration tests for GET /api/v1/tickets search query parameters."""

from datetime import datetime

from fastapi.testclient import TestClient


class TestSearchTickets:
    def test_search_by_keyword_matches_title_and_description(self, client: TestClient, sample_tickets):
        response = client.get("/api/v1/tickets", params={"q": "login"})

        assert response.status_code == 200
        titles = {item["title"] for item in response.json()}
        assert titles == {"Login page error", "Email delivery delay"}

    def test_search_by_title_matches_title_only(self, client: TestClient, sample_tickets):
        response = client.get("/api/v1/tickets", params={"title": "login"})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["title"] == "Login page error"

    def test_search_by_priority(self, client: TestClient, sample_tickets):
        response = client.get("/api/v1/tickets", params={"priority": "Low"})

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Printer offline"

    def test_search_by_status(self, client: TestClient, sample_tickets):
        response = client.get("/api/v1/tickets", params={"status": "In Progress"})

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Email delivery delay"

    def test_search_by_assigned_user(self, client: TestClient, sample_tickets, users):
        _, bob = users

        response = client.get("/api/v1/tickets", params={"assignedToId": bob.id})

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Login page error"

    def test_search_by_created_user(self, client: TestClient, sample_tickets, users):
        alice, _ = users

        response = client.get("/api/v1/tickets", params={"createdById": alice.id})

        assert response.status_code == 200
        titles = {item["title"] for item in response.json()}
        assert titles == {"Login page error", "Email delivery delay"}

    def test_search_unassigned_filter(self, client: TestClient, sample_tickets):
        response = client.get("/api/v1/tickets", params={"unassigned": True})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 2
        titles = {item["title"] for item in body}
        assert titles == {"Printer offline", "Email delivery delay"}
        assert all(item["assignee"] is None for item in body)

    def test_search_combined_filters_use_and_logic(self, client: TestClient, sample_tickets, users):
        alice, bob = users

        response = client.get(
            "/api/v1/tickets",
            params={
                "title": "login",
                "priority": "High",
                "status": "Open",
                "assignedToId": bob.id,
                "createdById": alice.id,
            },
        )

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Login page error"

    def test_search_combined_filters_return_empty_when_no_match(
        self,
        client: TestClient,
        sample_tickets,
        users,
    ):
        alice, _ = users

        response = client.get(
            "/api/v1/tickets",
            params={"title": "login", "priority": "Low", "createdById": alice.id},
        )

        assert response.status_code == 200
        assert response.json() == []

    def test_search_rejects_conflicting_filters(self, client: TestClient):
        response = client.get(
            "/api/v1/tickets",
            params={"unassigned": True, "assignedToId": 1},
        )

        assert response.status_code == 422

    def test_search_invalid_sort_returns_422(self, client: TestClient):
        response = client.get("/api/v1/tickets", params={"sort": "invalid"})

        assert response.status_code == 422

    def test_search_by_created_date_range(
        self,
        client: TestClient,
        sample_tickets,
        db_session,
    ):
        sample_tickets[0].created_at = datetime(2026, 1, 15, 10, 0, 0)
        sample_tickets[1].created_at = datetime(2026, 3, 10, 14, 30, 0)
        sample_tickets[2].created_at = datetime(2026, 7, 20, 9, 15, 0)
        db_session.commit()

        response = client.get(
            "/api/v1/tickets",
            params={"createdFrom": "2026-03-01", "createdTo": "2026-03-10"},
        )

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["title"] == "Printer offline"

    def test_search_rejects_invalid_created_date_range(self, client: TestClient):
        response = client.get(
            "/api/v1/tickets",
            params={"createdFrom": "2026-07-20", "createdTo": "2026-07-01"},
        )

        assert response.status_code == 422
