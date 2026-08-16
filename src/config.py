import logging
import sys
from typing import Final

import structlog

from .renderers import get_renderer
from .settings import LoggingSettings
from .redaction import redact_event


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


def _remove_toolkit_handler(
    root_logger: logging.Logger,
) -> None:
    """
    Remove only handlers previously installed by the toolkit.
    """

    handlers_to_remove = [
        handler
        for handler in root_logger.handlers
        if getattr(
            handler,
            TOOLKIT_HANDLER_MARKER,
            False,
        )
    ]

    for handler in handlers_to_remove:
        root_logger.removeHandler(handler)
        handler.close()


def _create_processor_formatter(
    settings: LoggingSettings,
) -> structlog.stdlib.ProcessorFormatter:
    """
    Create the formatter used by the standard-library logging handler.
    """

    renderer = get_renderer(
        settings.environment,
        colors=settings.colors,
    )

    return structlog.stdlib.ProcessorFormatter(
        processor=renderer,
        foreign_pre_chain=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_logger_name,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(
                fmt="iso",
                utc=True,
            ),
            redact_event,
        ],
    )

def _create_toolkit_handler(
    settings: LoggingSettings,
) -> logging.StreamHandler:
    """
    Create the stdout handler owned by the toolkit.
    """

    handler = logging.StreamHandler(sys.stdout)

    setattr(
        handler,
        TOOLKIT_HANDLER_MARKER,
        True,
    )

    handler.setLevel(
        _get_log_level(settings.level),
    )

    handler.setFormatter(
        _create_processor_formatter(settings),
    )

    return handler


def configure_logging(
    settings: LoggingSettings | None = None,
    *,
    force: bool = False,
) -> None:
    """
    Configure application logging.

    The configuration is idempotent by default.

    Use force=True to rebuild the toolkit-owned logging configuration.
    """

    global _CONFIGURED

    if settings is None:
        settings = LoggingSettings()

    level = _get_log_level(
        settings.level,
    )

    if _CONFIGURED and not force:
        return

    root_logger = logging.getLogger()

    _remove_toolkit_handler(
        root_logger,
    )

    root_logger.setLevel(level)

    toolkit_handler = _create_toolkit_handler(
        settings,
    )

    root_logger.addHandler(
        toolkit_handler,
    )

    renderer = get_renderer(
        settings.environment,
        colors=settings.colors,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_logger_name,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(
                fmt="iso",
                utc=True,
            ),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            redact_event,
            structlog.processors.UnicodeDecoder(),
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            level,
        ),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=False,
    )

    _CONFIGURED = True


def get_logger(
    name: str | None = None,
):
    """
    Return a structlog logger.
    """

    return structlog.get_logger(
        name or DEFAULT_LOGGER_NAME,
    )
