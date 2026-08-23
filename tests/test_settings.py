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
    for key in list(os.environ):
        if key.startswith("LOGGING__"):
            monkeypatch.delenv(key, raising=False)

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


def test_logging_settings_from_nested_environment(monkeypatch):
    for key in list(os.environ):
        if key.startswith("LOG_"):
            monkeypatch.delenv(key, raising=False)

    monkeypatch.setenv("LOGGING__LEVEL", "DEBUG")
    monkeypatch.setenv("LOGGING__ENVIRONMENT", "production")
    monkeypatch.setenv("LOGGING__COLORS", "false")
    monkeypatch.setenv("LOGGING__CONSOLE", "true")
    monkeypatch.setenv("LOGGING__FILE", "logs/app.log")
    monkeypatch.setenv("LOGGING__FILE_MAX_BYTES", "2048")
    monkeypatch.setenv("LOGGING__FILE_BACKUP_COUNT", "2")

    settings = LoggingSettings(_env_file=None)

    assert settings.level == "DEBUG"
    assert settings.environment == "production"
    assert settings.colors is False
    assert settings.console is True
    assert settings.file == "logs/app.log"
    assert settings.file_max_bytes == 2048
    assert settings.file_backup_count == 2


def test_logging_settings_from_object_maps_json_logs():
    class LegacyLoggingConfig:
        level = "INFO"
        json_logs = True

    settings = LoggingSettings.from_object(LegacyLoggingConfig())

    assert settings.environment == "production"


def test_logging_settings_from_object():
    class LoggingConfig:
        level = "WARNING"
        environment = "production"
        colors = False
        console = True
        file = "logs/app.log"
        file_max_bytes = 4096
        file_backup_count = 1

    settings = LoggingSettings.from_object(LoggingConfig())

    assert settings.level == "WARNING"
    assert settings.environment == "production"
    assert settings.colors is False
    assert settings.file == "logs/app.log"
    assert settings.file_max_bytes == 4096
    assert settings.file_backup_count == 1


def test_logging_settings_from_env_file(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("LOG_") or key.startswith("LOGGING__"):
            monkeypatch.delenv(key, raising=False)

    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "LOGGING__LEVEL=WARNING",
                "LOGGING__ENVIRONMENT=production",
                "LOGGING__COLORS=false",
                "LOGGING__CONSOLE=true",
                "LOGGING__FILE=logs/app.log",
                "LOGGING__FILE_MAX_BYTES=2048",
                "LOGGING__FILE_BACKUP_COUNT=2",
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
