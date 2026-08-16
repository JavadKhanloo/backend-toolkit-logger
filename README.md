# backend-toolkit-logger

Reusable structured logging for FastAPI.

## Install in a new project

```bash
uv add fastapi --extra standard
uv add git+https://github.com/JavadKhanloo/backend-toolkit-logger
```

Copy `.env.example` to `.env` and change values if needed.

## Use

```python
from fastapi import FastAPI
from backend_toolkit_logger import get_logger, setup_fastapi

app = FastAPI()
setup_fastapi(app)

logger = get_logger(__name__)


@app.get("/health")
def health():
    logger.info("health_checked")
    return {"status": "ok"}
```

The Python import is `backend_toolkit_logger` because package names cannot contain `-`.

`setup_fastapi` reads `.env`, configures console and file logging, and adds request-context middleware.

## Run

```bash
uv run fastapi dev
```

This starts the FastAPI dev server. Open `/health` to see request logs in the console and in `logs/app.log`.
