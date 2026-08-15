import json
import re

from src import (
    LoggingSettings,
    configure_logging,
    get_logger,
)


_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def _plain_text(value: str) -> str:
    return _ANSI_ESCAPE.sub("", value)


def test_production_renderer_outputs_json(capsys):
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
    assert output["level"] == "info"
    assert "timestamp" in output


def test_development_renderer_outputs_human_readable_log(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="development",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info(
        "user_created",
        user_id=123,
    )

    captured = capsys.readouterr()
    output = _plain_text(captured.out)

    assert "user_created" in output
    assert "user_id=123" in output 
