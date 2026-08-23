from typing import Any, Literal, Self

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


LoggingEnvironment = Literal[
    "development",
    "production",
]


class LoggingSettings(BaseSettings):
    """
    Configuration for the toolkit logging system.

    Both standalone names (`LOG_LEVEL`) and nested config-package
    names (`LOGGING__LEVEL`) are accepted.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    level: str = Field(
        default="INFO",
        validation_alias=AliasChoices(
            "LOG_LEVEL",
            "LOGGING__LEVEL",
            "level",
        ),
        description="Minimum log level.",
    )

    environment: LoggingEnvironment = Field(
        default="development",
        validation_alias=AliasChoices(
            "LOG_ENVIRONMENT",
            "LOGGING__ENVIRONMENT",
            "environment",
        ),
        description="Current application environment.",
    )

    colors: bool = Field(
        default=True,
        validation_alias=AliasChoices(
            "LOG_COLORS",
            "LOGGING__COLORS",
            "colors",
        ),
        description="Enable ANSI colors for development logs.",
    )

    console: bool = Field(
        default=True,
        validation_alias=AliasChoices(
            "LOG_CONSOLE",
            "LOGGING__CONSOLE",
            "console",
        ),
        description="Write logs to stdout.",
    )

    file: str | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "LOG_FILE",
            "LOGGING__FILE",
            "file",
        ),
        description="Optional log file path.",
    )

    file_max_bytes: int = Field(
        default=10 * 1024 * 1024,
        validation_alias=AliasChoices(
            "LOG_FILE_MAX_BYTES",
            "LOGGING__FILE_MAX_BYTES",
            "file_max_bytes",
        ),
        description="Rotate the log file after this many bytes.",
    )

    file_backup_count: int = Field(
        default=5,
        validation_alias=AliasChoices(
            "LOG_FILE_BACKUP_COUNT",
            "LOGGING__FILE_BACKUP_COUNT",
            "file_backup_count",
        ),
        description="Number of rotated log files to keep.",
    )

    @classmethod
    def from_object(cls, config: Any) -> Self:
        """
        Build settings from any object with compatible attributes.

        This accepts `backend_toolkit_config.LoggingConfig` without
        importing that package.
        """

        environment = getattr(config, "environment", None)
        if environment is None:
            environment = (
                "production" if getattr(config, "json_logs", False) else "development"
            )

        return cls(
            level=getattr(config, "level", "INFO"),
            environment=environment,
            colors=getattr(config, "colors", True),
            console=getattr(config, "console", True),
            file=getattr(config, "file", None),
            file_max_bytes=getattr(config, "file_max_bytes", 10 * 1024 * 1024),
            file_backup_count=getattr(config, "file_backup_count", 5),
            _env_file=None,
        )
