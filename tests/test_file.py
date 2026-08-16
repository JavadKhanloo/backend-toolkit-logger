import json
import logging
from logging.handlers import RotatingFileHandler

import pytest

from backend_toolkit_logger import (
    LoggingSettings,
    configure_logging,
    get_logger,
)


@pytest.fixture(autouse=True)
def _release_log_files():
    yield
    configure_logging(
        LoggingSettings(),
        force=True,
    )


def _toolkit_handlers() -> list[logging.Handler]:
    root_logger = logging.getLogger()

    return [
        handler
        for handler in root_logger.handlers
        if getattr(
            handler,
            "_toolkit_logging_handler",
            False,
        )
    ]


def _flush_toolkit_handlers() -> None:
    for handler in _toolkit_handlers():
        handler.flush()


def test_logs_to_console_and_file(tmp_path, capsys):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
            file=str(log_file),
        ),
        force=True,
    )

    get_logger("test").info(
        "user_created",
        user_id=123,
    )
    _flush_toolkit_handlers()

    captured = capsys.readouterr()
    console_output = json.loads(captured.out)
    file_output = json.loads(log_file.read_text(encoding="utf-8"))

    assert console_output["event"] == "user_created"
    assert console_output["user_id"] == 123
    assert file_output["event"] == "user_created"
    assert file_output["user_id"] == 123


def test_file_only_when_console_disabled(tmp_path, capsys):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
            console=False,
            file=str(log_file),
        ),
        force=True,
    )

    get_logger("test").info("file_only")
    _flush_toolkit_handlers()

    captured = capsys.readouterr()
    file_output = json.loads(log_file.read_text(encoding="utf-8"))

    assert captured.out == ""
    assert file_output["event"] == "file_only"


def test_console_only_when_log_file_is_missing(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    get_logger("test").info("console_only")

    handlers = _toolkit_handlers()

    assert len(handlers) == 1
    assert isinstance(handlers[0], logging.StreamHandler)
    assert "console_only" in capsys.readouterr().out


def test_file_handler_creates_parent_directories(tmp_path):
    log_file = tmp_path / "nested" / "dir" / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
            console=False,
            file=str(log_file),
        ),
        force=True,
    )

    get_logger("test").info("nested_file")
    _flush_toolkit_handlers()

    assert log_file.exists()
    assert "nested_file" in log_file.read_text(encoding="utf-8")


def test_file_output_is_json_in_development(tmp_path, capsys):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="development",
            colors=False,
            file=str(log_file),
        ),
        force=True,
    )

    get_logger("test").info("mixed_outputs")
    _flush_toolkit_handlers()

    captured = capsys.readouterr()
    file_output = json.loads(log_file.read_text(encoding="utf-8"))

    assert "mixed_outputs" in captured.out
    assert file_output["event"] == "mixed_outputs"


def test_file_handler_is_rotating(tmp_path):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
            console=False,
            file=str(log_file),
        ),
        force=True,
    )

    handlers = _toolkit_handlers()

    assert len(handlers) == 1
    assert isinstance(handlers[0], RotatingFileHandler)
    assert handlers[0].maxBytes == 10 * 1024 * 1024
    assert handlers[0].backupCount == 5


def test_log_file_rotates_when_max_bytes_exceeded(tmp_path):
    log_file = tmp_path / "app.log"

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
            console=False,
            file=str(log_file),
            file_max_bytes=400,
            file_backup_count=2,
        ),
        force=True,
    )

    logger = get_logger("test")

    for index in range(30):
        logger.info(
            "rotation_message",
            index=index,
            payload="x" * 80,
        )

    _flush_toolkit_handlers()

    assert log_file.exists()
    assert (tmp_path / "app.log.1").exists()
