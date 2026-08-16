import json
import logging

from backend_toolkit_logger import (
    LoggingSettings,
    bind_context,
    clear_context,
    configure_logging,
)


def test_stdlib_logging_uses_toolkit_json_renderer(capsys):
    clear_context()

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    logger = logging.getLogger("third_party")

    logger.info(
        "library_started",
    )

    captured = capsys.readouterr()

    lines = [
        line
        for line in captured.out.splitlines()
        if line.strip()
    ]

    assert len(lines) == 1

    output = json.loads(lines[0])

    assert output["event"] == "library_started"
    assert output["level"] == "info"
    assert output["logger"] == "third_party"

    clear_context()

def test_stdlib_logging_includes_context(capsys):
    clear_context()

    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    bind_context(
        request_id="req-123",
        user_id=42,
    )

    logger = logging.getLogger("third_party")

    logger.info(
        "database_query",
    )

    captured = capsys.readouterr()

    output = json.loads(
        captured.out,
    )

    assert output["event"] == "database_query"
    assert output["level"] == "info"
    assert output["logger"] == "third_party"
    assert output["request_id"] == "req-123"
    assert output["user_id"] == 42

    clear_context()    