"""Monitor macOS Messages chat.db for new incoming messages."""

import asyncio
import logging
import os
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Awaitable

logger = logging.getLogger(__name__)

CHAT_DB_PATH = Path.home() / "Library" / "Messages" / "chat.db"

# Query to fetch messages newer than a given ROWID.
# chat.db schema: message table joined to handle (sender) and chat (conversation).
_NEW_MESSAGES_SQL = """
SELECT
    m.ROWID,
    m.guid,
    m.text,
    m.date,
    m.is_from_me,
    m.cache_has_attachments,
    m.associated_message_type,
    m.associated_message_guid,
    h.id AS sender,
    c.chat_identifier,
    c.display_name AS group_name
FROM message m
LEFT JOIN handle h ON m.handle_id = h.ROWID
LEFT JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
LEFT JOIN chat c ON cmj.chat_id = c.ROWID
WHERE m.ROWID > ?
ORDER BY m.ROWID ASC
"""

_ATTACHMENT_SQL = """
SELECT
    a.filename,
    a.mime_type,
    a.transfer_name
FROM attachment a
JOIN message_attachment_join maj ON a.ROWID = maj.attachment_id
WHERE maj.message_id = ?
"""


@dataclass
class Attachment:
    filename: str | None
    mime_type: str | None
    transfer_name: str | None


@dataclass
class IncomingMessage:
    rowid: int
    guid: str
    text: str | None
    timestamp: int
    is_from_me: bool
    sender: str | None
    chat_identifier: str | None
    group_name: str | None
    attachments: list[Attachment] = field(default_factory=list)
    # Tapbacks / reactions
    associated_message_type: int = 0
    associated_message_guid: str | None = None

    @property
    def is_tapback(self) -> bool:
        return self.associated_message_type != 0


MessageCallback = Callable[[IncomingMessage], Awaitable[None]]


class MessageWatcher:
    """Polls chat.db for new messages and invokes a callback for each."""

    def __init__(
        self,
        callback: MessageCallback,
        db_path: str | Path | None = None,
        poll_interval: float = 1.5,
    ):
        self.callback = callback
        self.db_path = str(db_path or CHAT_DB_PATH)
        self.poll_interval = poll_interval
        self._last_rowid: int = 0
        self._running = False

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_last_rowid(self, conn: sqlite3.Connection) -> None:
        """Set the high-water mark to the current max ROWID so we only get new messages."""
        row = conn.execute("SELECT MAX(ROWID) as max_id FROM message").fetchone()
        self._last_rowid = row["max_id"] or 0
        logger.info("Message watcher starting from ROWID %d", self._last_rowid)

    def _fetch_new_messages(self, conn: sqlite3.Connection) -> list[IncomingMessage]:
        rows = conn.execute(_NEW_MESSAGES_SQL, (self._last_rowid,)).fetchall()
        messages: list[IncomingMessage] = []
        for row in rows:
            msg = IncomingMessage(
                rowid=row["ROWID"],
                guid=row["guid"],
                text=row["text"],
                timestamp=row["date"],
                is_from_me=bool(row["is_from_me"]),
                sender=row["sender"],
                chat_identifier=row["chat_identifier"],
                group_name=row["group_name"],
                associated_message_type=row["associated_message_type"] or 0,
                associated_message_guid=row["associated_message_guid"],
            )
            if row["cache_has_attachments"]:
                att_rows = conn.execute(_ATTACHMENT_SQL, (row["ROWID"],)).fetchall()
                msg.attachments = [
                    Attachment(
                        filename=a["filename"],
                        mime_type=a["mime_type"],
                        transfer_name=a["transfer_name"],
                    )
                    for a in att_rows
                ]
            messages.append(msg)
            self._last_rowid = row["ROWID"]
        return messages

    async def run(self) -> None:
        """Start the polling loop. Runs until stop() is called."""
        if not os.path.exists(self.db_path):
            logger.error("chat.db not found at %s", self.db_path)
            raise FileNotFoundError(f"chat.db not found at {self.db_path}")

        conn = self._get_connection()
        self._init_last_rowid(conn)
        self._running = True
        logger.info("Message watcher started (polling every %.1fs)", self.poll_interval)

        try:
            while self._running:
                try:
                    messages = self._fetch_new_messages(conn)
                    for msg in messages:
                        await self.callback(msg)
                except sqlite3.DatabaseError as exc:
                    logger.warning("DB read error (will retry): %s", exc)
                await asyncio.sleep(self.poll_interval)
        finally:
            conn.close()
            logger.info("Message watcher stopped")

    def stop(self) -> None:
        self._running = False
