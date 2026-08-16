from fastapi import FastAPI

from src import (
    LoggingSettings,
    RequestContextMiddleware,
    configure_logging,
    get_logger,
)


configure_logging(
    LoggingSettings(
        level="INFO",
        environment="development",
        colors=True,
    ),
)

app = FastAPI()
app.add_middleware(RequestContextMiddleware)

logger = get_logger(__name__)


@app.get("/health")
def health():
    logger.info("health_checked")
    return {"status": "ok"}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    logger.info(
        "user_loaded",
        user_id=user_id,
    )
    return {"id": user_id}


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(app)

    client.get("/health")
    client.get("/users/42")
