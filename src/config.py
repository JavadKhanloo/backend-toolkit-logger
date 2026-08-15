import logging
import sys
from typing import Final

import structlog

from .renderers import get_renderer
from .settings import LoggingSettings


_CONFIGURED: bool = False

DEFAULT_LOGGER_NAME: Final[str] = "toolkit"
TOOLKIT_HANDLER_MARKER: Final[str] = "_toolkit_logging_handler"


def _get_log_level(level_name: str) -> int:
    level = logging.getLevelNamesMapping().get(
        level_name.upper(),
    )

    if level is None:
        raise ValueError(
            f"Invalid logging level: {level_name}",
        )

    return level


def _remove_toolkit_handler(root_logger: logging.Logger) -> None:
    """
    Remove only the handler previously installed by the toolkit.

    External handlers, such as pytest or uvicorn handlers,
    are intentionally left untouched.
    """

    handlers_to_remove = [
        handler
        for handler in root_logger.handlers
        if getattr(handler, TOOLKIT_HANDLER_MARKER, False)
    ]

    for handler in handlers_to_remove:
        root_logger.removeHandler(handler)
        handler.close()


def _create_toolkit_handler() -> logging.StreamHandler:
    """
    Create the stdout handler owned by the toolkit.
    """

    handler = logging.StreamHandler(sys.stdout)

    setattr(
        handler,
        TOOLKIT_HANDLER_MARKER,
        True,
    )

    handler.setFormatter(
        logging.Formatter("%(message)s"),
    )

    return handler


def configure_logging(
    settings: LoggingSettings | None = None,
    *,
    force: bool = False,
) -> None:
    """
    Configure the application logging system.

    Calling this function multiple times is safe.

    By default, once logging has been configured, subsequent calls
    are ignored.

    Pass force=True when the toolkit logging configuration must
    be rebuilt.
    """

    global _CONFIGURED

    if settings is None:
        settings = LoggingSettings()

    level = _get_log_level(settings.level)

    if _CONFIGURED and not force:
        return

    root_logger = logging.getLogger()

    _remove_toolkit_handler(root_logger)

    root_logger.setLevel(level)

    toolkit_handler = _create_toolkit_handler()

    toolkit_handler.setLevel(level)

    root_logger.addHandler(toolkit_handler)

    renderer = get_renderer(
        settings.environment,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(
                fmt="iso",
                utc=True,
            ),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            level,
        ),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=False,
    )

    _CONFIGURED = True


def get_logger(name: str | None = None):
    """
    Return a structlog logger.
    """

    return structlog.get_logger(
        name or DEFAULT_LOGGER_NAME,
    )