# Troubleshooting

## "chat.db not found"

The relay can't find `~/Library/Messages/chat.db`. Ensure:
- Messages.app has been opened at least once
- You're signed into iMessage
- The app running the relay has Full Disk Access (System Settings > Privacy & Security)

## "osascript not found"

The relay must run on macOS. It uses `osascript` to execute AppleScript.

## Messages send but don't appear in the app

- Check that the message watcher is running (look for "Message watcher started" in logs)
- Verify Full Disk Access is granted
- Try increasing the poll interval if the Mac is under heavy load

## Android app can't connect

- Verify the relay is running: `curl http://<mac-ip>:8765/api/health`
- Check that both devices are on the same network (or connected via Tailscale)
- Ensure the auth token matches exactly
- Check firewall settings on the Mac

## "Send failed" errors

- Verify the recipient is reachable via iMessage (try sending from Messages.app directly)
- Check that Messages.app is running and signed in
- Look at relay logs for the specific AppleScript error

## High CPU usage from polling

Increase the poll interval in your `.env`:
```
OPENLINK_POLL_INTERVAL=3.0
```

## WebSocket disconnects frequently

This is normal on mobile networks. The client auto-reconnects with exponential backoff. If it's excessive, check your network stability or try Tailscale for a more stable connection.
