from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


LoggingEnvironment = Literal[
    "development",
    "production",
]


class LoggingSettings(BaseSettings):
    """
    Configuration for the toolkit logging system.
    """

    model_config = SettingsConfigDict(
        env_prefix="LOG_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    level: str = Field(
        default="INFO",
        description="Minimum log level.",
    )

    environment: LoggingEnvironment = Field(
        default="development",
        description="Current application environment.",
    )

    colors: bool = Field(
        default=True,
        description="Enable ANSI colors for development logs.",
    )

    console: bool = Field(
        default=True,
        description="Write logs to stdout.",
    )

    file: str | None = Field(
        default=None,
        description="Optional log file path.",
    )

    file_max_bytes: int = Field(
        default=10 * 1024 * 1024,
        description="Rotate the log file after this many bytes.",
    )

    file_backup_count: int = Field(
        default=5,
        description="Number of rotated log files to keep.",
    )