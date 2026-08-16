import json
import re

import structlog

from backend_toolkit_logger import (
    LoggingSettings,
    configure_logging,
    get_logger,
    get_renderer,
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

    assert "[info]" in output
    assert "user_created" in output
    assert "user_id=123" in output
    assert "[info     ]" not in output
    assert "user_created                " not in output 


def test_development_renderer_can_disable_colors():
    renderer = get_renderer(
        "development",
        colors=False,
    )

    assert isinstance(
        renderer,
        structlog.dev.ConsoleRenderer,
    )


def test_production_renderer_is_json_renderer():
    renderer = get_renderer(
        "production",
    )

    assert isinstance(
        renderer,
        structlog.processors.JSONRenderer,
    )