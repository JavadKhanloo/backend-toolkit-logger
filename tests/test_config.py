import logging

import pytest

from backend_toolkit_logger import (
    LoggingSettings,
    configure_logging,
    get_logger,
)


def test_configure_logging_is_idempotent(capsys):
    configure_logging(
        LoggingSettings(
            environment="development",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info("first_message")

    configure_logging()

    logger.info("second_message")

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 2

    assert "first_message" in lines[0]
    assert "second_message" in lines[1]


def test_configure_logging_can_be_forced(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="development",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info("info_message")

    configure_logging(
        LoggingSettings(
            level="ERROR",
            environment="development",
        ),
        force=True,
    )

    logger.info("hidden_message")
    logger.error("error_message")

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 2

    assert "info_message" in lines[0]
    assert "error_message" in lines[1]

    assert "hidden_message" not in captured.out


def test_invalid_log_level():
    with pytest.raises(
        ValueError,
        match="Invalid logging level",
    ):
        configure_logging(
            LoggingSettings(
                level="NOT_A_LEVEL",
            ),
            force=True,
        )


def test_force_does_not_remove_external_handlers():
    root_logger = logging.getLogger()

    external_handler = logging.NullHandler()

    root_logger.addHandler(external_handler)

    try:
        configure_logging(
            LoggingSettings(level="INFO"),
            force=True,
        )

        assert external_handler in root_logger.handlers

    finally:
        root_logger.removeHandler(external_handler)


def test_force_does_not_duplicate_toolkit_handlers():
    root_logger = logging.getLogger()

    configure_logging(force=True)

    first_handlers = [
        handler
        for handler in root_logger.handlers
        if getattr(
            handler,
            "_toolkit_logging_handler",
            False,
        )
    ]

    configure_logging(force=True)

    second_handlers = [
        handler
        for handler in root_logger.handlers
        if getattr(
            handler,
            "_toolkit_logging_handler",
            False,
        )
    ]

    assert len(first_handlers) == 1
    assert len(second_handlers) == 1