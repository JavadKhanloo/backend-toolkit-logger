import json

from backend_toolkit_logger import (
    LoggingSettings,
    configure_logging,
    get_logger,
)


def test_logger_outputs_structured_json(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info(
        "user_created",
        user_id=123,
        email="user@example.com",
    )

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 1

    output = json.loads(lines[0])

    assert output["event"] == "user_created"
    assert output["user_id"] == 123
    assert output["email"] == "user@example.com"
    assert output["level"] == "info"
    assert "timestamp" in output


def test_logger_respects_log_level(capsys):
    configure_logging(
        LoggingSettings(
            level="WARNING",
            environment="production",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info("this_should_not_be_logged")
    logger.warning("this_should_be_logged")

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 1

    output = json.loads(lines[0])

    assert output["event"] == "this_should_be_logged"
    assert output["level"] == "warning"


def test_logger_exception_includes_exception_information(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    logger = get_logger("test")

    try:
        raise ValueError("something went wrong")
    except ValueError:
        logger.exception("operation_failed")

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 1

    output = json.loads(lines[0])

    assert output["event"] == "operation_failed"
    assert output["level"] == "error"
    assert "exception" in output
    assert "ValueError" in output["exception"]
