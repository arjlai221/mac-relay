"""AppleScript bridge for sending iMessages via Messages.app."""

import logging
import subprocess

logger = logging.getLogger(__name__)


def _run_applescript(script: str) -> tuple[bool, str]:
    """Execute an AppleScript and return (success, output/error)."""
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return True, result.stdout.strip()
        logger.warning("AppleScript failed: %s", result.stderr.strip())
        return False, result.stderr.strip()
    except subprocess.TimeoutExpired:
        logger.error("AppleScript timed out")
        return False, "Script timed out"
    except FileNotFoundError:
        logger.error("osascript not found — this must run on macOS")
        return False, "osascript not found"


def _escape(text: str) -> str:
    """Escape a string for use inside AppleScript double quotes."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def send_message(recipient: str, text: str) -> bool:
    """Send a text iMessage to a phone number or email address.

    Args:
        recipient: Phone number (e.g. +15551234567) or email address.
        text: The message body.

    Returns:
        True if the message was sent successfully.
    """
    script = f'''
tell application "Messages"
    set targetService to 1st account whose service type = iMessage
    set targetBuddy to participant "{_escape(recipient)}" of targetService
    send "{_escape(text)}" to targetBuddy
end tell
'''
    ok, err = _run_applescript(script)
    if not ok:
        logger.error("Failed to send message to %s: %s", recipient, err)
    return ok


def send_attachment(recipient: str, file_path: str) -> bool:
    """Send a file attachment via iMessage.

    Args:
        recipient: Phone number or email address.
        file_path: Absolute POSIX path to the file on the Mac.

    Returns:
        True if the attachment was sent successfully.
    """
    script = f'''
tell application "Messages"
    set targetService to 1st account whose service type = iMessage
    set targetBuddy to participant "{_escape(recipient)}" of targetService
    set theAttachment to POSIX file "{_escape(file_path)}"
    send theAttachment to targetBuddy
end tell
'''
    ok, err = _run_applescript(script)
    if not ok:
        logger.error("Failed to send attachment to %s: %s", recipient, err)
    return ok


def send_to_group(group_name: str, text: str) -> bool:
    """Send a text message to a named group chat.

    Args:
        group_name: The display name of the group chat in Messages.app.
        text: The message body.

    Returns:
        True if the message was sent successfully.
    """
    script = f'''
tell application "Messages"
    set targetChat to chat "{_escape(group_name)}"
    send "{_escape(text)}" to targetChat
end tell
'''
    ok, err = _run_applescript(script)
    if not ok:
        logger.error("Failed to send to group '%s': %s", group_name, err)
    return ok
