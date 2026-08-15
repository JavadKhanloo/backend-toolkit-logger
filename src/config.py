import logging
import sys

import structlog

from .settings import LoggingSettings


def configure_logging(
    settings: LoggingSettings | None = None,
) -> None:
    """
    Configure the application logging system.

    This function should be called once during application startup.
    """

    if settings is None:
        settings = LoggingSettings()

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=settings.level,
        force=True,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            settings.level,
        ),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None):
    """
    Return a configured structlog logger.
    """

    return structlog.get_logger(name)