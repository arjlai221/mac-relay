"""Read-only access to the macOS Messages chat.db."""

import sqlite3
from dataclasses import dataclass

from relay.config import settings


@dataclass
class ConversationPreview:
    chat_id: str
    display_name: str | None
    last_message_text: str | None
    last_message_date: int
    is_group: bool
    participants: list[str]


@dataclass
class MessageRow:
    rowid: int
    guid: str
    text: str | None
    date: int
    is_from_me: bool
    sender: str | None
    has_attachments: bool
    associated_message_type: int


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{settings.chat_db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def get_conversations(limit: int = 50, offset: int = 0) -> list[ConversationPreview]:
    conn = _connect()
    try:
        rows = conn.execute(
            """
            SELECT
                c.chat_identifier,
                c.display_name,
                c.style AS is_group,
                m.text AS last_text,
                m.date AS last_date
            FROM chat c
            LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
            LEFT JOIN message m ON cmj.message_id = m.ROWID
            WHERE m.ROWID = (
                SELECT MAX(cmj2.message_id)
                FROM chat_message_join cmj2
                WHERE cmj2.chat_id = c.ROWID
            )
            ORDER BY m.date DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

        conversations = []
        for row in rows:
            chat_id = row["chat_identifier"]
            participants = _get_participants(conn, chat_id)
            conversations.append(
                ConversationPreview(
                    chat_id=chat_id,
                    display_name=row["display_name"],
                    last_message_text=row["last_text"],
                    last_message_date=row["last_date"] or 0,
                    is_group=bool(row["is_group"]),
                    participants=participants,
                )
            )
        return conversations
    finally:
        conn.close()


def _get_participants(conn: sqlite3.Connection, chat_id: str) -> list[str]:
    rows = conn.execute(
        """
        SELECT h.id
        FROM handle h
        JOIN chat_handle_join chj ON h.ROWID = chj.handle_id
        JOIN chat c ON chj.chat_id = c.ROWID
        WHERE c.chat_identifier = ?
        """,
        (chat_id,),
    ).fetchall()
    return [r["id"] for r in rows]


def get_messages(
    chat_id: str, limit: int = 50, before_rowid: int | None = None
) -> list[MessageRow]:
    conn = _connect()
    try:
        if before_rowid:
            rows = conn.execute(
                """
                SELECT m.ROWID, m.guid, m.text, m.date, m.is_from_me,
                       m.cache_has_attachments, m.associated_message_type,
                       h.id AS sender
                FROM message m
                JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
                JOIN chat c ON cmj.chat_id = c.ROWID
                LEFT JOIN handle h ON m.handle_id = h.ROWID
                WHERE c.chat_identifier = ? AND m.ROWID < ?
                ORDER BY m.ROWID DESC
                LIMIT ?
                """,
                (chat_id, before_rowid, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT m.ROWID, m.guid, m.text, m.date, m.is_from_me,
                       m.cache_has_attachments, m.associated_message_type,
                       h.id AS sender
                FROM message m
                JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
                JOIN chat c ON cmj.chat_id = c.ROWID
                LEFT JOIN handle h ON m.handle_id = h.ROWID
                WHERE c.chat_identifier = ?
                ORDER BY m.ROWID DESC
                LIMIT ?
                """,
                (chat_id, limit),
            ).fetchall()

        return [
            MessageRow(
                rowid=r["ROWID"],
                guid=r["guid"],
                text=r["text"],
                date=r["date"],
                is_from_me=bool(r["is_from_me"]),
                sender=r["sender"],
                has_attachments=bool(r["cache_has_attachments"]),
                associated_message_type=r["associated_message_type"] or 0,
            )
            for r in rows
        ]
    finally:
        conn.close()
