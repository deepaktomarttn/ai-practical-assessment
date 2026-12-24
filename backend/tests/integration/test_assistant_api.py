"""Integration tests for the AI assistant API."""

from fastapi.testclient import TestClient


class TestAssistantChat:
    def test_assistant_chat_requires_user_header(self, db_client: TestClient):
        response = db_client.post(
            "/api/v1/assistant/chat",
            json={"message": "What is the SLA policy?"},
        )
        assert response.status_code == 400

    def test_sla_question_returns_grounded_reply(
        self,
        db_client: TestClient,
        seed_users: list,
    ):
        alice = seed_users[0]
        response = db_client.post(
            "/api/v1/assistant/chat",
            headers={"X-User-Id": str(alice.id)},
            json={"message": "What is your ticket resolution or SLA policy?"},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["conversation_id"]
        assert body["retrieval_sources"]
        assert len(body["reply"]) > 20

    def test_list_and_get_conversations(
        self,
        db_client: TestClient,
        seed_users: list,
    ):
        alice = seed_users[0]
        headers = {"X-User-Id": str(alice.id)}
        chat = db_client.post(
            "/api/v1/assistant/chat",
            headers=headers,
            json={"message": "Hello from list test"},
        )
        assert chat.status_code == 200
        conv_id = chat.json()["conversation_id"]

        listed = db_client.get("/api/v1/assistant/conversations", headers=headers)
        assert listed.status_code == 200
        items = listed.json()
        assert any(item["id"] == conv_id for item in items)

        detail = db_client.get(
            f"/api/v1/assistant/conversations/{conv_id}",
            headers=headers,
        )
        assert detail.status_code == 200
        body = detail.json()
        assert body["id"] == conv_id
        assert len(body["messages"]) >= 2

    def test_unsupported_question_via_api(
        self,
        db_client: TestClient,
        seed_users: list,
    ):
        alice = seed_users[0]
        response = db_client.post(
            "/api/v1/assistant/chat",
            headers={"X-User-Id": str(alice.id)},
            json={"message": "xyzzy quantum flarbax pricing 99999"},
        )
        assert response.status_code == 200
        reply = response.json()["reply"].lower()
        assert "do not have" in reply or "knowledge base" in reply
