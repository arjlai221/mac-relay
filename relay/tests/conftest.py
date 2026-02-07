"""Shared test fixtures."""

import pytest


@pytest.fixture(autouse=True)
def _reset_settings():
    """Ensure test isolation for settings."""
    from relay.config import settings
    original_token = settings.auth_token
    yield
    settings.auth_token = original_token
