import json
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend_toolkit_logger import (
    LoggingSettings,
    RequestContextMiddleware,
    configure_logging,
    get_context,
    get_logger,
    setup_fastapi,
)


def _create_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)

    @app.get("/health")
    def health():
        logger = get_logger("app")
        logger.info("health_checked")
        return {"status": "ok"}

    @app.get("/fail")
    def fail():
        raise RuntimeError("boom")

    return app


def _configure_production_logging() -> None:
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )


def _parse_events(output: str) -> list[dict]:
    events = []

    for line in output.splitlines():
        if not line.strip():
            continue

        event = json.loads(line)

        if event.get("logger") in {"http", "app"}:
            events.append(event)

    return events


def test_middleware_logs_request_lifecycle(capsys):
    _configure_production_logging()

    client = TestClient(_create_app())
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    events = {
        event["event"]: event
        for event in _parse_events(capsys.readouterr().out)
    }

    assert events["request_started"]["method"] == "GET"
    assert events["request_started"]["path"] == "/health"
    assert events["health_checked"]["request_id"] == events["request_started"]["request_id"]
    assert events["request_finished"]["status_code"] == 200


def test_middleware_uses_incoming_request_id(capsys):
    _configure_production_logging()

    client = TestClient(_create_app())
    response = client.get(
        "/health",
        headers={"X-Request-ID": "req-123"},
    )

    assert response.headers["X-Request-ID"] == "req-123"

    events = _parse_events(capsys.readouterr().out)

    assert all(event["request_id"] == "req-123" for event in events)


def test_middleware_generates_request_id_when_missing():
    _configure_production_logging()

    client = TestClient(_create_app())
    response = client.get("/health")

    request_id = response.headers["X-Request-ID"]

    UUID(request_id)


def test_middleware_clears_context_after_request():
    _configure_production_logging()

    client = TestClient(_create_app())
    client.get("/health")

    assert get_context() == {}


def test_middleware_does_not_leak_context_between_requests(capsys):
    _configure_production_logging()

    client = TestClient(_create_app())

    client.get("/health", headers={"X-Request-ID": "req-a"})
    client.get("/health", headers={"X-Request-ID": "req-b"})

    events = _parse_events(capsys.readouterr().out)
    request_ids = [
        event["request_id"]
        for event in events
        if event["event"] == "request_started"
    ]

    assert request_ids == ["req-a", "req-b"]


def test_middleware_logs_failed_requests(capsys):
    _configure_production_logging()

    client = TestClient(
        _create_app(),
        raise_server_exceptions=True,
    )

    with pytest.raises(RuntimeError, match="boom"):
        client.get("/fail")

    events = {
        event["event"]: event
        for event in _parse_events(capsys.readouterr().out)
    }

    assert events["request_started"]["path"] == "/fail"
    assert events["request_failed"]["request_id"] == events["request_started"]["request_id"]
    assert "exception" in events["request_failed"]
    assert "request_finished" not in events
    assert get_context() == {}


def test_setup_fastapi_configures_logging_and_middleware(capsys):
    app = FastAPI()

    @app.get("/health")
    def health():
        logger = get_logger("app")
        logger.info("health_checked")
        return {"status": "ok"}

    setup_fastapi(
        app,
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    response = TestClient(app).get(
        "/health",
        headers={"X-Request-ID": "req-setup"},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req-setup"

    events = {
        event["event"]: event
        for event in _parse_events(capsys.readouterr().out)
    }

    assert events["request_started"]["request_id"] == "req-setup"
    assert events["health_checked"]["path"] == "/health"
    assert events["request_finished"]["status_code"] == 200
    assert get_context() == {}
