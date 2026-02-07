# Mac Relay Setup Guide

## 1. Prerequisites

- macOS 12 (Monterey) or later
- Python 3.11+
- Apple ID signed into Messages.app with iMessage active
- Full Disk Access for Terminal (System Settings > Privacy & Security > Full Disk Access)

## 2. Grant Full Disk Access

The relay reads `~/Library/Messages/chat.db`, which is protected by macOS. You must grant Full Disk Access to whichever app runs the relay:

1. Open **System Settings** > **Privacy & Security** > **Full Disk Access**
2. Click the **+** button and add **Terminal.app** (or iTerm, etc.)
3. Restart your terminal

## 3. Install and Run

```bash
git clone https://github.com/your-username/openlink.git
cd openlink/relay
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m relay.main
```

## 4. Note Your Auth Token

On first run, the relay generates and prints a secure auth token:

```
Auth token: abc123...xyz
```

Copy this token. You'll paste it into the Android app to pair.

## 5. Configure (Optional)

Create a `.env` file in the `relay/` directory:

```env
OPENLINK_PORT=8765
OPENLINK_AUTH_TOKEN=your-custom-token
OPENLINK_POLL_INTERVAL=1.5
OPENLINK_LOG_LEVEL=INFO
```

## 6. Keep It Running

Use `tmux`, `screen`, or a launchd plist to keep the relay running when you close the terminal.

Example launchd plist at `~/Library/LaunchAgents/com.openlink.relay.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openlink.relay</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/openlink/relay/.venv/bin/python</string>
        <string>-m</string>
        <string>relay.main</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/openlink/relay</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

Load it with: `launchctl load ~/Library/LaunchAgents/com.openlink.relay.plist`

## 7. Remote Access

See the [README](../README.md) for Tailscale and Cloudflare Tunnel options.
