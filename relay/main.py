"""Entry point for the OpenLink relay server."""

import logging
import sys

import uvicorn

from relay.config import settings


def main() -> None:
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    logger = logging.getLogger("openlink")

    if sys.platform != "darwin":
        logger.warning(
            "OpenLink relay requires macOS. Current platform: %s", sys.platform
        )

    logger.info("Starting OpenLink relay on %s:%d", settings.host, settings.port)
    logger.info("Auth token: %s", settings.auth_token)

    uvicorn.run(
        "relay.server.app:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
