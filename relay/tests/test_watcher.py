"""Unit tests for the message watcher using a mock chat.db."""

import asyncio
import sqlite3
import tempfile
from pathlib import Path

import pytest

from relay.bridge.message_watcher import MessageWatcher, IncomingMessage

# Minimal chat.db schema (subset of Apple's actual schema)
_CREATE_SCHEMA = """
CREATE TABLE handle (
    ROWID INTEGER PRIMARY KEY,
    id TEXT NOT NULL
);
CREATE TABLE chat (
    ROWID INTEGER PRIMARY KEY,
    chat_identifier TEXT NOT NULL,
    display_name TEXT,
    style INTEGER DEFAULT 0
);
CREATE TABLE message (
    ROWID INTEGER PRIMARY KEY,
    guid TEXT NOT NULL,
    text TEXT,
    date INTEGER,
    is_from_me INTEGER DEFAULT 0,
    handle_id INTEGER,
    cache_has_attachments INTEGER DEFAULT 0,
    associated_message_type INTEGER DEFAULT 0,
    associated_message_guid TEXT
);
CREATE TABLE chat_message_join (
    chat_id INTEGER,
    message_id INTEGER
);
CREATE TABLE attachment (
    ROWID INTEGER PRIMARY KEY,
    filename TEXT,
    mime_type TEXT,
    transfer_name TEXT
);
CREATE TABLE message_attachment_join (
    message_id INTEGER,
    attachment_id INTEGER
);
"""


@pytest.fixture
def mock_chat_db(tmp_path):
    db_path = tmp_path / "chat.db"
    conn = sqlite3.connect(str(db_path))
    conn.executescript(_CREATE_SCHEMA)
    # Seed data
    conn.execute("INSERT INTO handle VALUES (1, '+15551234567')")
    conn.execute("INSERT INTO chat VALUES (1, 'iMessage;-;+15551234567', NULL, 0)")
    conn.commit()
    conn.close()
    return db_path


def _insert_message(db_path, rowid, text, handle_id=1, chat_id=1, is_from_me=0):
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        "INSERT INTO message (ROWID, guid, text, date, is_from_me, handle_id, cache_has_attachments) "
        "VALUES (?, ?, ?, 700000000000, ?, ?, 0)",
        (rowid, f"guid-{rowid}", text, is_from_me, handle_id),
    )
    conn.execute("INSERT INTO chat_message_join VALUES (?, ?)", (chat_id, rowid))
    conn.commit()
    conn.close()


@pytest.mark.asyncio
async def test_detects_new_messages(mock_chat_db):
    # Insert an existing message before the watcher starts
    _insert_message(mock_chat_db, 1, "old message")

    received: list[IncomingMessage] = []

    async def on_message(msg: IncomingMessage):
        received.append(msg)

    watcher = MessageWatcher(callback=on_message, db_path=mock_chat_db, poll_interval=0.1)

    task = asyncio.create_task(watcher.run())
    await asyncio.sleep(0.2)

    # Now insert a new message
    _insert_message(mock_chat_db, 2, "hello from test")
    await asyncio.sleep(0.3)

    watcher.stop()
    await task

    assert len(received) == 1
    assert received[0].text == "hello from test"
    assert received[0].sender == "+15551234567"
    assert received[0].rowid == 2


@pytest.mark.asyncio
async def test_skips_old_messages(mock_chat_db):
    _insert_message(mock_chat_db, 1, "old message")

    received: list[IncomingMessage] = []

    async def on_message(msg: IncomingMessage):
        received.append(msg)

    watcher = MessageWatcher(callback=on_message, db_path=mock_chat_db, poll_interval=0.1)

    task = asyncio.create_task(watcher.run())
    await asyncio.sleep(0.3)

    watcher.stop()
    await task

    assert len(received) == 0


@pytest.mark.asyncio
async def test_multiple_messages_in_order(mock_chat_db):
    _insert_message(mock_chat_db, 1, "old")

    received: list[IncomingMessage] = []

    async def on_message(msg: IncomingMessage):
        received.append(msg)

    watcher = MessageWatcher(callback=on_message, db_path=mock_chat_db, poll_interval=0.1)
    task = asyncio.create_task(watcher.run())
    await asyncio.sleep(0.2)

    _insert_message(mock_chat_db, 2, "first")
    _insert_message(mock_chat_db, 3, "second")
    await asyncio.sleep(0.3)

    watcher.stop()
    await task

    assert [m.text for m in received] == ["first", "second"]


@pytest.mark.asyncio
async def test_db_not_found():
    async def noop(msg):
        pass

    watcher = MessageWatcher(callback=noop, db_path="/nonexistent/chat.db")
    with pytest.raises(FileNotFoundError):
        await watcher.run()
