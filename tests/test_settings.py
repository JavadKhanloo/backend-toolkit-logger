from src import LoggingSettings


def test_default_logging_settings():
    settings = LoggingSettings()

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

    settings = LoggingSettings()

    assert settings.level == "DEBUG"
    assert settings.environment == "production"
    assert settings.console is False
    assert settings.file == "logs/app.log"
    assert settings.file_max_bytes == 1024
    assert settings.file_backup_count == 3
