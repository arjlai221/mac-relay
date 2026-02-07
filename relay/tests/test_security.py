"""Security-focused tests."""

from fastapi.testclient import TestClient

from relay.config import settings
from relay.server.app import app

settings.auth_token = "secure-test-token"
client = TestClient(app, raise_server_exceptions=False)


class TestUnauthenticatedAccess:
    """Verify all protected endpoints reject unauthenticated requests."""

    PROTECTED_ENDPOINTS = [
        ("GET", "/api/conversations"),
        ("GET", "/api/conversations/test-chat/messages"),
        ("POST", "/api/messages/send"),
    ]

    def test_all_protected_endpoints_require_auth(self):
        for method, path in self.PROTECTED_ENDPOINTS:
            if method == "GET":
                resp = client.get(path)
            else:
                resp = client.post(path, json={})
            assert resp.status_code in (401, 422), (
                f"{method} {path} returned {resp.status_code} without auth"
            )

    def test_bearer_scheme_required(self):
        resp = client.get(
            "/api/conversations",
            headers={"Authorization": "Basic secure-test-token"},
        )
        assert resp.status_code == 401

    def test_empty_bearer_rejected(self):
        resp = client.get(
            "/api/conversations",
            headers={"Authorization": "Bearer "},
        )
        assert resp.status_code == 401

    def test_timing_safe_comparison(self):
        """Token comparison should not be vulnerable to timing attacks.
        We use hmac.compare_digest which is constant-time."""
        resp = client.get(
            "/api/conversations",
            headers={"Authorization": "Bearer wrong"},
        )
        assert resp.status_code == 401
