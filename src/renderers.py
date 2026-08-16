import structlog


def get_renderer(
    environment: str,
    *,
    colors: bool = True,
) -> structlog.types.Processor:
    """
    Return the appropriate renderer for the logging environment.
    """

    if environment == "development":
        return structlog.dev.ConsoleRenderer(
            colors=colors,
            pad_event_to=0,
            pad_level=False,
        )

    if environment == "production":
        return structlog.processors.JSONRenderer()

    raise ValueError(
        f"Unsupported logging environment: {environment}",
    )