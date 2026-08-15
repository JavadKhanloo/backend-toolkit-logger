from typing import Any

import structlog


def bind_context(**values: Any) -> None:
    """
    Bind values to the current logging context.

    Bound values will automatically be included in subsequent logs
    created in the current execution context.
    """

    structlog.contextvars.bind_contextvars(**values)


def clear_context() -> None:
    """
    Clear all values from the current logging context.
    """

    structlog.contextvars.clear_contextvars()


def get_context() -> dict[str, Any]:
    """
    Return a copy of the current logging context.
    """

    return structlog.contextvars.get_contextvars()