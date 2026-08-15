import sys

import structlog


def get_renderer(
    environment: str,
) -> structlog.types.Processor:
    if environment == "development":
        return structlog.dev.ConsoleRenderer(
            colors=sys.stdout.isatty(),
        )

    if environment == "production":
        return structlog.processors.JSONRenderer()

    raise ValueError(
        f"Unsupported logging environment: {environment}",
    )