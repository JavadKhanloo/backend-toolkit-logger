from src import LoggingSettings


def test_default_logging_settings():
    settings = LoggingSettings()

    assert settings.level == "INFO"
    assert settings.environment == "development"
    assert settings.console is True
    assert settings.file is None


def test_logging_settings_from_environment(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("LOG_ENVIRONMENT", "production")
    monkeypatch.setenv("LOG_CONSOLE", "false")
    monkeypatch.setenv("LOG_FILE", "logs/app.log")

    settings = LoggingSettings()

    assert settings.level == "DEBUG"
    assert settings.environment == "production"
    assert settings.console is False
    assert settings.file == "logs/app.log"
