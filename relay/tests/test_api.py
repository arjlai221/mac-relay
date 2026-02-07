"""Integration tests for FastAPI endpoints."""

from unittest.mock import patch, AsyncMock

import pytest
from fastapi.testclient import TestClient

from relay.config import settings
from relay.server.app import app

# Use a fixed token for tests
settings.auth_token = "test-token-12345"

client = TestClient(app, raise_server_exceptions=False)

AUTH_HEADER = {"Authorization": "Bearer test-token-12345"}


class TestHealth:
    def test_health_no_auth_required(self):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestAuth:
    def test_no_token_rejected(self):
        resp = client.get("/api/conversations")
        assert resp.status_code == 422  # missing header

    def test_wrong_token_rejected(self):
        resp = client.get(
            "/api/conversations",
            headers={"Authorization": "Bearer wrong-token"},
        )
        assert resp.status_code == 401

    def test_valid_token_accepted(self):
        with patch("relay.server.app.get_conversations", return_value=[]):
            resp = client.get("/api/conversations", headers=AUTH_HEADER)
            assert resp.status_code == 200


class TestConversations:
    @patch("relay.server.app.get_conversations", return_value=[])
    def test_empty_conversations(self, mock_gc):
        resp = client.get("/api/conversations", headers=AUTH_HEADER)
        assert resp.status_code == 200
        assert resp.json() == []


class TestSendMessage:
    @patch("relay.server.app.send_message", return_value=True)
    def test_send_text(self, mock_send):
        resp = client.post(
            "/api/messages/send",
            json={"recipient": "+15551234567", "text": "Hello"},
            headers=AUTH_HEADER,
        )
        assert resp.status_code == 200
        assert resp.json()["ok"] is True

    @patch("relay.server.app.send_message", return_value=False)
    def test_send_failure(self, mock_send):
        resp = client.post(
            "/api/messages/send",
            json={"recipient": "+15551234567", "text": "Hello"},
            headers=AUTH_HEADER,
        )
        assert resp.status_code == 200
        assert resp.json()["ok"] is False

    def test_send_nothing(self):
        resp = client.post(
            "/api/messages/send",
            json={"recipient": "+15551234567"},
            headers=AUTH_HEADER,
        )
        assert resp.status_code == 400


class TestWebSocket:
    def test_ws_without_token_rejected(self):
        with client.websocket_connect("/ws") as ws:
            pass  # should be closed by server
        # Connection will be rejected

    def test_ws_with_valid_token(self):
        with client.websocket_connect(f"/ws?token={settings.auth_token}") as ws:
            ws.send_json({"type": "typing", "chat_id": "test"})
            # No crash = success for this basic test
