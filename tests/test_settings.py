import os

from backend_toolkit_logger import LoggingSettings


def test_default_logging_settings():
    settings = LoggingSettings(_env_file=None)

    assert settings.level == "INFO"
    assert settings.environment == "development"
    assert settings.console is True
    assert settings.file is None
    assert settings.file_max_bytes == 10 * 1024 * 1024
    assert settings.file_backup_count == 5


def test_logging_settings_from_environment(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("LOG_ENVIRONMENT", "production")
    monkeypatch.setenv("LOG_CONSOLE", "false")
    monkeypatch.setenv("LOG_FILE", "logs/app.log")
    monkeypatch.setenv("LOG_FILE_MAX_BYTES", "1024")
    monkeypatch.setenv("LOG_FILE_BACKUP_COUNT", "3")

    settings = LoggingSettings(_env_file=None)

    assert settings.level == "DEBUG"
    assert settings.environment == "production"
    assert settings.console is False
    assert settings.file == "logs/app.log"
    assert settings.file_max_bytes == 1024
    assert settings.file_backup_count == 3


def test_logging_settings_from_env_file(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("LOG_"):
            monkeypatch.delenv(key, raising=False)

    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "LOG_LEVEL=WARNING",
                "LOG_ENVIRONMENT=production",
                "LOG_COLORS=false",
                "LOG_CONSOLE=true",
                "LOG_FILE=logs/app.log",
                "LOG_FILE_MAX_BYTES=2048",
                "LOG_FILE_BACKUP_COUNT=2",
            ]
        ),
        encoding="utf-8",
    )

    settings = LoggingSettings(_env_file=env_file)

    assert settings.level == "WARNING"
    assert settings.environment == "production"
    assert settings.colors is False
    assert settings.console is True
    assert settings.file == "logs/app.log"
    assert settings.file_max_bytes == 2048
    assert settings.file_backup_count == 2
