"""Relay server configuration."""

import secrets
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All settings can be overridden via environment variables or a .env file."""

    model_config = {"env_file": ".env", "env_prefix": "OPENLINK_"}

    # Server
    host: str = "0.0.0.0"
    port: int = 8765
    log_level: str = "INFO"

    # Authentication — auto-generated on first run if not set
    auth_token: str = Field(default_factory=lambda: secrets.token_urlsafe(32))

    # Message watcher
    poll_interval: float = 1.5
    chat_db_path: str = str(Path.home() / "Library" / "Messages" / "chat.db")

    # Attachments
    upload_dir: str = str(Path.home() / ".openlink" / "uploads")
    max_attachment_bytes: int = 100 * 1024 * 1024  # 100 MB
    allowed_attachment_types: list[str] = [
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/heic",
        "video/mp4",
        "video/quicktime",
        "audio/mpeg",
        "audio/m4a",
        "application/pdf",
    ]

    # Database
    openlink_db_path: str = str(Path.home() / ".openlink" / "openlink.db")


settings = Settings()
