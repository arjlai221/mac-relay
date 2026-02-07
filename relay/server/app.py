"""FastAPI application — REST endpoints and WebSocket for the relay."""

import asyncio
import json
import logging
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from pydantic import BaseModel

from relay.bridge.imessage_bridge import send_attachment, send_message, send_to_group
from relay.bridge.message_watcher import IncomingMessage, MessageWatcher
from relay.config import settings
from relay.db.openlink_db import init_db
from relay.db.chat_db import get_conversations, get_messages
from relay.server.auth import require_auth, require_ws_auth

logger = logging.getLogger(__name__)

# --- Connected WebSocket clients ---
_ws_clients: set[WebSocket] = set()


async def _broadcast_to_clients(data: dict) -> None:
    payload = json.dumps(data)
    dead: list[WebSocket] = []
    for ws in _ws_clients:
        try:
            await ws.send_text(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _ws_clients.discard(ws)


async def _on_new_message(msg: IncomingMessage) -> None:
    """Callback invoked by the MessageWatcher for each new message."""
    await _broadcast_to_clients(
        {
            "type": "new_message",
            "guid": msg.guid,
            "text": msg.text,
            "timestamp": msg.timestamp,
            "is_from_me": msg.is_from_me,
            "sender": msg.sender,
            "chat_identifier": msg.chat_identifier,
            "group_name": msg.group_name,
            "is_tapback": msg.is_tapback,
            "attachments": [
                {"filename": a.filename, "mime_type": a.mime_type}
                for a in msg.attachments
            ],
        }
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(Path(settings.openlink_db_path).parent, exist_ok=True)
    await init_db()

    watcher = MessageWatcher(
        callback=_on_new_message,
        db_path=settings.chat_db_path,
        poll_interval=settings.poll_interval,
    )
    watcher_task = asyncio.create_task(watcher.run())

    logger.info("Auth token: %s", settings.auth_token)
    yield

    # Shutdown
    watcher.stop()
    watcher_task.cancel()
    try:
        await watcher_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="OpenLink Relay", version="0.1.0", lifespan=lifespan)

Auth = Annotated[str, Depends(require_auth)]


# --- Request / Response models ---


class SendMessageRequest(BaseModel):
    recipient: str
    text: str | None = None
    attachment_ref: str | None = None
    group_name: str | None = None


class SendMessageResponse(BaseModel):
    ok: bool
    error: str | None = None


# --- Endpoints ---


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/conversations")
async def list_conversations(
    _token: Auth,
    limit: int = 50,
    offset: int = 0,
):
    convos = get_conversations(limit=limit, offset=offset)
    return [
        {
            "chat_id": c.chat_id,
            "display_name": c.display_name,
            "last_message_text": c.last_message_text,
            "last_message_date": c.last_message_date,
            "is_group": c.is_group,
            "participants": c.participants,
        }
        for c in convos
    ]


@app.get("/api/conversations/{chat_id}/messages")
async def conversation_messages(
    chat_id: str,
    _token: Auth,
    limit: int = 50,
    before: int | None = None,
):
    msgs = get_messages(chat_id, limit=limit, before_rowid=before)
    return [
        {
            "rowid": m.rowid,
            "guid": m.guid,
            "text": m.text,
            "date": m.date,
            "is_from_me": m.is_from_me,
            "sender": m.sender,
            "has_attachments": m.has_attachments,
        }
        for m in msgs
    ]


@app.post("/api/messages/send", response_model=SendMessageResponse)
async def send(req: SendMessageRequest, _token: Auth):
    attachment_path = None
    if req.attachment_ref:
        attachment_path = os.path.join(settings.upload_dir, req.attachment_ref)
        if not os.path.isfile(attachment_path):
            raise HTTPException(status_code=400, detail="Attachment not found")

    if req.group_name:
        text = req.text or ""
        ok = send_to_group(req.group_name, text)
    elif attachment_path:
        ok = send_attachment(req.recipient, attachment_path)
    elif req.text:
        ok = send_message(req.recipient, req.text)
    else:
        raise HTTPException(status_code=400, detail="Nothing to send")

    return SendMessageResponse(ok=ok, error=None if ok else "Send failed")


@app.post("/api/attachments/upload")
async def upload_attachment(file: UploadFile, _token: Auth):
    if file.size and file.size > settings.max_attachment_bytes:
        raise HTTPException(status_code=413, detail="File too large")

    ext = Path(file.filename).suffix if file.filename else ""
    ref = f"{uuid.uuid4().hex}{ext}"
    dest = os.path.join(settings.upload_dir, ref)

    with open(dest, "wb") as f:
        while chunk := await file.read(1024 * 256):
            f.write(chunk)

    return {"ref": ref, "filename": file.filename}


# --- WebSocket ---


@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    _token: str = Depends(require_ws_auth),
):
    await websocket.accept()
    _ws_clients.add(websocket)
    logger.info("WebSocket client connected (%d total)", len(_ws_clients))
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            # Client can send typing indicators, read receipts, etc.
            if msg.get("type") == "typing":
                await _broadcast_to_clients(
                    {"type": "typing", "chat_id": msg.get("chat_id")}
                )
            elif msg.get("type") == "read":
                await _broadcast_to_clients(
                    {"type": "read", "chat_id": msg.get("chat_id")}
                )
    except WebSocketDisconnect:
        pass
    finally:
        _ws_clients.discard(websocket)
        logger.info("WebSocket client disconnected (%d remaining)", len(_ws_clients))
