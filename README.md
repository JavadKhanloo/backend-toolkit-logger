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

Nested `LOGGING__*` names are the shared format. Standalone `LOG_*` names still work.

| Variable | Default | Description |
| --- | --- | --- |
| `LOGGING__LEVEL` | `INFO` | Minimum log level |
| `LOGGING__ENVIRONMENT` | `development` | `development` (console) or `production` (JSON) |
| `LOGGING__COLORS` | `true` | ANSI colors for development logs |
| `LOGGING__CONSOLE` | `true` | Write logs to stdout |
| `LOGGING__FILE` | — | Optional rotating log file |
| `LOGGING__FILE_MAX_BYTES` | `10485760` | Rotate after this many bytes |
| `LOGGING__FILE_BACKUP_COUNT` | `5` | Rotated files to keep |

Pass the config package `logging` group so one `.env` drives both packages:

```python
from backend_toolkit_config import get_settings
from backend_toolkit_logger import setup_fastapi

settings = get_settings()
setup_fastapi(app, settings=settings.logging)
```

## Run

```bash
uv run fastapi dev
```

This starts the FastAPI dev server. Open `/health` to see request logs in the console and in `logs/app.log`.
