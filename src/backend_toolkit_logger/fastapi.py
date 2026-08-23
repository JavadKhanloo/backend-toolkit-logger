from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware

from .config import configure_logging, get_logger
from .context import bind_context, clear_context
from .settings import LoggingSettings


logger = get_logger("http")


class RequestContextMiddleware(BaseHTTPMiddleware):
    """
    Add request-scoped context to the logging context.
    """

    async def dispatch(
        self,
        request: Request,
        call_next,
    ):
        request_id = request.headers.get(
            "X-Request-ID",
        )

        if not request_id:
            request_id = str(uuid4())

        bind_context(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )

        try:
            logger.info(
                "request_started",
            )

            response = await call_next(request)

            logger.info(
                "request_finished",
                status_code=response.status_code,
            )

            response.headers["X-Request-ID"] = request_id

            return response

        except Exception:
            logger.exception(
                "request_failed",
            )

            raise

        finally:
            clear_context()


def setup_fastapi(
    app: FastAPI,
    settings: LoggingSettings | Any | None = None,
    *,
    force: bool = False,
) -> None:
    """
    Configure logging and attach request-context middleware.

    Pass the config package `logging` group so one `.env` drives both packages.
    """

    if settings is not None and not isinstance(settings, LoggingSettings):
        settings = LoggingSettings.from_object(settings)

    configure_logging(
        settings,
        force=force,
    )
    app.add_middleware(RequestContextMiddleware)
