# Architecture

## Overview

OpenLink is a two-component system:

1. **Mac Relay Server** — Python/FastAPI process running on macOS
2. **Android Client** — Flutter app

There is no separate backend. The Mac relay IS the server.

## Mac Relay

### AppleScript Bridge (`relay/bridge/imessage_bridge.py`)

Sends iMessages by executing AppleScript via `osascript`. This is the only way to programmatically send iMessages without reverse-engineering Apple's protocols.

### Message Watcher (`relay/bridge/message_watcher.py`)

Polls `~/Library/Messages/chat.db` (SQLite) for new rows in the `message` table. This database is maintained by Messages.app and contains all iMessage/SMS history.

The watcher tracks the last seen ROWID and emits new messages to connected WebSocket clients.

### API Server (`relay/server/app.py`)

FastAPI application providing:
- REST endpoints for conversations, messages, sending, attachments
- WebSocket endpoint for real-time message streaming
- Token-based authentication

### Database Layer

- **chat.db** (read-only): macOS Messages database. We never write to it.
- **openlink.db** (read-write): Our own database for pairing tokens, preferences, outbound queue.

## Android Client

Standard Flutter app with Provider for state management. Connects to the relay via HTTP (REST) and WebSocket (real-time).

## Security

- All communication should be over TLS (via Tailscale or Cloudflare Tunnel)
- Auth token generated with `secrets.token_urlsafe(32)`
- Token comparison uses `hmac.compare_digest` (constant-time)
- Message content never logged at INFO level
