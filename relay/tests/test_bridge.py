"""Unit tests for the AppleScript bridge."""

from unittest.mock import patch, MagicMock
import subprocess

from relay.bridge.imessage_bridge import (
    send_message,
    send_attachment,
    send_to_group,
    _escape,
)


def _mock_run_success(*args, **kwargs):
    result = MagicMock()
    result.returncode = 0
    result.stdout = ""
    result.stderr = ""
    return result


def _mock_run_failure(*args, **kwargs):
    result = MagicMock()
    result.returncode = 1
    result.stdout = ""
    result.stderr = "Messages got an error: buddy not found"
    return result


class TestEscape:
    def test_escape_quotes(self):
        assert _escape('say "hello"') == 'say \\"hello\\"'

    def test_escape_backslash(self):
        assert _escape("path\\to") == "path\\\\to"

    def test_no_escape_needed(self):
        assert _escape("hello world") == "hello world"


class TestSendMessage:
    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_success)
    def test_send_success(self, mock_run):
        assert send_message("+15551234567", "Hello") is True
        mock_run.assert_called_once()
        script = mock_run.call_args[0][1]
        assert "+15551234567" in script
        assert "Hello" in script

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_failure)
    def test_send_failure(self, mock_run):
        assert send_message("+15551234567", "Hello") is False

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=subprocess.TimeoutExpired("osascript", 30))
    def test_send_timeout(self, mock_run):
        assert send_message("+15551234567", "Hello") is False

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_success)
    def test_send_to_email(self, mock_run):
        assert send_message("user@example.com", "Hi") is True
        script = mock_run.call_args[0][1]
        assert "user@example.com" in script

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_success)
    def test_message_with_special_chars(self, mock_run):
        assert send_message("+15551234567", 'He said "hi" & bye') is True


class TestSendAttachment:
    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_success)
    def test_send_attachment_success(self, mock_run):
        assert send_attachment("+15551234567", "/tmp/photo.jpg") is True
        script = mock_run.call_args[0][1]
        assert "POSIX file" in script
        assert "/tmp/photo.jpg" in script

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_failure)
    def test_send_attachment_failure(self, mock_run):
        assert send_attachment("+15551234567", "/tmp/photo.jpg") is False


class TestSendToGroup:
    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_success)
    def test_group_send_success(self, mock_run):
        assert send_to_group("Family Chat", "Hello everyone") is True
        script = mock_run.call_args[0][1]
        assert "Family Chat" in script

    @patch("relay.bridge.imessage_bridge.subprocess.run", side_effect=_mock_run_failure)
    def test_group_send_failure(self, mock_run):
        assert send_to_group("Family Chat", "Hello everyone") is False
