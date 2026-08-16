from collections.abc import Mapping
from typing import Any

import structlog


REDACTED_VALUE = "***REDACTED***"


DEFAULT_SENSITIVE_KEYS = frozenset(
    {
        "password",
        "passwd",
        "pwd",
        "token",
        "access_token",
        "refresh_token",
        "id_token",
        "api_key",
        "apikey",
        "secret",
        "client_secret",
        "authorization",
        "proxy_authorization",
        "cookie",
        "set_cookie",
    }
)


def _normalize_key(key: Any) -> str:
    return str(key).strip().lower()


def _is_sensitive_key(
    key: Any,
    sensitive_keys: frozenset[str],
) -> bool:
    return _normalize_key(key) in sensitive_keys


def redact_value(
    value: Any,
    *,
    sensitive_keys: frozenset[str] = DEFAULT_SENSITIVE_KEYS,
) -> Any:
    """
    Recursively redact sensitive values.
    """

    if isinstance(value, Mapping):
        return {
            key: (
                REDACTED_VALUE
                if _is_sensitive_key(
                    key,
                    sensitive_keys,
                )
                else redact_value(
                    item,
                    sensitive_keys=sensitive_keys,
                )
            )
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            redact_value(
                item,
                sensitive_keys=sensitive_keys,
            )
            for item in value
        ]

    if isinstance(value, tuple):
        return tuple(
            redact_value(
                item,
                sensitive_keys=sensitive_keys,
            )
            for item in value
        )

    return value


def redact_event(
    logger: Any,
    method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """
    Structlog processor that redacts sensitive values.
    """

    return redact_value(event_dict)