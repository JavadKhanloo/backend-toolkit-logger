# backend-toolkit-logger

Reusable structured logging for FastAPI.

## Install from GitHub

```bash
uv add git+https://github.com/YOUR_GITHUB_USERNAME/backend-toolkit-logger
```

Or with pip:

```bash
pip install git+https://github.com/YOUR_GITHUB_USERNAME/backend-toolkit-logger
```

## Use in FastAPI

Copy `.env.example` to `.env`, then:

```python
from fastapi import FastAPI
from src import get_logger, setup_fastapi

app = FastAPI()
setup_fastapi(app)

logger = get_logger(__name__)


@app.get("/health")
def health():
    logger.info("health_checked")
    return {"status": "ok"}
```

`setup_fastapi` reads `.env`, configures logging, and adds request-context middleware.
