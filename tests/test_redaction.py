import json

from backend_toolkit_logger import (
    LoggingSettings,
    bind_context,
    clear_context,
    configure_logging,
    get_logger,
    bind_context,
    clear_context,
)

from backend_toolkit_logger.redaction import (
    REDACTED_VALUE,
    redact_value,
)

def test_redacts_sensitive_value():
    value = {
        "username": "sadeq",
        "password": "super-secret",
    }

    result = redact_value(value)

    assert result == {
        "username": "sadeq",
        "password": REDACTED_VALUE,
    }


def test_redaction_is_case_insensitive():
    value = {
        "PASSWORD": "secret",
        "Authorization": "Bearer abc",
    }

    result = redact_value(value)

    assert result["PASSWORD"] == REDACTED_VALUE
    assert result["Authorization"] == REDACTED_VALUE


def test_redacts_nested_values():
    value = {
        "user": {
            "username": "sadeq",
            "credentials": {
                "password": "secret",
                "token": "abc",
            },
        },
    }

    result = redact_value(value)

    assert result["user"]["username"] == "sadeq"
    assert result["user"]["credentials"]["password"] == REDACTED_VALUE
    assert result["user"]["credentials"]["token"] == REDACTED_VALUE


def test_redacts_values_inside_list():
    value = {
        "users": [
            {
                "username": "alice",
                "password": "alice-secret",
            },
            {
                "username": "bob",
                "password": "bob-secret",
            },
        ],
    }

    result = redact_value(value)

    assert result["users"][0]["username"] == "alice"
    assert result["users"][0]["password"] == REDACTED_VALUE

    assert result["users"][1]["username"] == "bob"
    assert result["users"][1]["password"] == REDACTED_VALUE


def test_redacts_values_inside_tuple():
    value = (
        {
            "token": "secret-token",
        },
        {
            "name": "test",
        },
    )

    result = redact_value(value)

    assert result[0]["token"] == REDACTED_VALUE
    assert result[1]["name"] == "test"


def test_non_sensitive_values_are_preserved():
    value = {
        "name": "sadeq",
        "age": 30,
        "active": True,
        "score": 10.5,
        "none": None,
    }

    result = redact_value(value)

    assert result == value


def test_original_value_is_not_mutated():
    value = {
        "password": "secret",
        "user": {
            "token": "abc",
        },
    }

    redact_value(value)

    assert value == {
        "password": "secret",
        "user": {
            "token": "abc",
        },
    }

def test_structlog_redacts_sensitive_values(capsys):
    configure_logging(
        LoggingSettings(
            level="INFO",
            environment="production",
        ),
        force=True,
    )

    logger = get_logger("test")

    logger.info(
        "user_authenticated",
        username="sadeq",
        password="super-secret",
        access_token="very-secret-token",
    )

    captured = capsys.readouterr()

    output = json.loads(
        captured.out,
    )

    assert output["event"] == "user_authenticated"
    assert output["username"] == "sadeq"

    assert output["password"] == "***REDACTED***"
    assert output["access_token"] == "***REDACTED***"
    

def test_context_values_are_redacted(capsys):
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
        authorization="Bearer super-secret-token",
        user_id=42,
    )

    logger = get_logger("test")

    logger.info(
        "request_started",
    )

    captured = capsys.readouterr()

    output = json.loads(
        captured.out,
    )

    assert output["request_id"] == "req-123"
    assert output["user_id"] == 42
    assert output["authorization"] == "***REDACTED***"

    clear_context()
        