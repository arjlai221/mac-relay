"""Token-based authentication for the relay API."""

import hmac
import logging
from typing import Annotated

from fastapi import Depends, Header, HTTPException, WebSocket, status

from relay.config import settings

logger = logging.getLogger(__name__)


def _verify_token(token: str) -> bool:
    return hmac.compare_digest(token, settings.auth_token)


async def require_auth(authorization: Annotated[str, Header()]) -> str:
    """FastAPI dependency that validates the Bearer token."""
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not _verify_token(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authentication token",
        )
    return token


async def require_ws_auth(websocket: WebSocket) -> str:
    """Validate the token from the WebSocket query string (?token=...)."""
    token = websocket.query_params.get("token", "")
    if not _verify_token(token):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        raise HTTPException(status_code=403, detail="Invalid token")
    return token
