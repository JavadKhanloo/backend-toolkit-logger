from src import LoggingSettings


def test_default_logging_settings():
    settings = LoggingSettings()

    assert settings.level == "INFO"
    assert settings.environment == "development"


def test_logging_settings_from_environment(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("LOG_ENVIRONMENT", "production")

    settings = LoggingSettings()

    assert settings.level == "DEBUG"
    assert settings.environment == "production"
