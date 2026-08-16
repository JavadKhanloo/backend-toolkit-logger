from backend_toolkit_logger import (
    LoggingSettings,
    bind_context,
    clear_context,
    configure_logging,
    get_logger,
)


configure_logging(
    LoggingSettings(
        level="INFO",
        environment="development",
        colors=False,
    ),
)

logger = get_logger(__name__)


bind_context(
    request_id="req-123",
    user_id=42,
)

logger.info(
    "application_started",
)

logger.info(
    "user_loaded",
)

clear_context()

logger.info(
    "application_finished",
)