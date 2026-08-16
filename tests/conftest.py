import pytest

from backend_toolkit_logger import LoggingSettings


@pytest.fixture(autouse=True)
def _ignore_project_env_file(monkeypatch):
    original_init = LoggingSettings.__init__

    def init_without_project_env(self, *args, **kwargs):
        kwargs.setdefault("_env_file", None)
        return original_init(self, *args, **kwargs)

    monkeypatch.setattr(
        LoggingSettings,
        "__init__",
        init_without_project_env,
    )
