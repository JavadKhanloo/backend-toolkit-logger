from backend_toolkit_logger import configure_logging, get_logger


configure_logging()

logger = get_logger(__name__)


logger.debug(
    "debug_message",
    value=123,
)

logger.info(
    "application_started",
    version="1.0.0",
)

logger.warning(
    "low_disk_space",
    available_gb=2,
)

try:
    1 / 0
except ZeroDivisionError:
    logger.exception(
        "calculation_failed",
        operation="division",
    )