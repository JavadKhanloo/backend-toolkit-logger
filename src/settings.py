from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


LoggingEnvironment = Literal["development", "production"]


class LoggingSettings(BaseSettings):
    """
    Configuration for the toolkit logging system.

    Values can be provided through environment variables.
    """

    model_config = SettingsConfigDict(
        env_prefix="LOG_",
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