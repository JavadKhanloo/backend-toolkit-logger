import asyncio
import json

from backend_toolkit_logger import (
    LoggingSettings,
    bind_context,
    clear_context,
    configure_logging,
    get_context,
    get_logger,
)


def test_bind_context():
    clear_context()

    bind_context(
        request_id="req-123",
        user_id=42,
    )

    context = get_context()

    assert context["request_id"] == "req-123"
    assert context["user_id"] == 42

    clear_context()


def test_context_is_included_in_log(capsys):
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

    logger = get_logger("test")

    logger.info(
        "user_created",
    )

    captured = capsys.readouterr()

    output = json.loads(
        captured.out,
    )

    assert output["event"] == "user_created"
    assert output["request_id"] == "req-123"
    assert output["user_id"] == 42

    clear_context()


def test_clear_context():
    clear_context()

    bind_context(
        request_id="req-123",
        user_id=42,
    )

    assert get_context() == {
        "request_id": "req-123",
        "user_id": 42,
    }

    clear_context()

    assert get_context() == {}


def test_bind_context_overwrites_existing_value():
    clear_context()

    bind_context(
        request_id="req-123",
    )

    bind_context(
        request_id="req-456",
    )

    context = get_context()

    assert context["request_id"] == "req-456"

    clear_context()


async def _worker(
    request_id: str,
    delay: float,
) -> str:
    clear_context()

    bind_context(
        request_id=request_id,
    )

    await asyncio.sleep(delay)

    context = get_context()

    return context["request_id"]


def test_context_is_isolated_between_async_tasks():
    async def run():
        results = await asyncio.gather(
            _worker("request-a", 0.02),
            _worker("request-b", 0.01),
        )

        return results

    results = asyncio.run(run())

    assert results == [
        "request-a",
        "request-b",
    ]