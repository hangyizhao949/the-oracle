"""Application settings loaded from environment variables."""

from pathlib import Path
from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict, SettingsError

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ENV_FILE = REPOSITORY_ROOT / ".env"


class Settings(BaseSettings):
    """Runtime configuration with explicit database connection URLs."""

    model_config = SettingsConfigDict(env_file=DEFAULT_ENV_FILE, extra="ignore")

    database_url: PostgresDsn = Field(validation_alias="DATABASE_URL")
    test_database_url: PostgresDsn | None = Field(
        default=None, validation_alias="TEST_DATABASE_URL"
    )
    reading_provider: Literal["mock", "openai_compatible"] = Field(
        default="mock", validation_alias="READING_PROVIDER"
    )
    llm_api_key: str | None = Field(default=None, validation_alias="LLM_API_KEY")
    llm_base_url: str = Field(
        default="https://api.deepseek.com/v1", validation_alias="LLM_BASE_URL"
    )
    llm_model: str = Field(default="deepseek-chat", validation_alias="LLM_MODEL")
    llm_timeout_seconds: float = Field(default=30.0, gt=0, validation_alias="LLM_TIMEOUT_SECONDS")
    llm_max_tokens: int = Field(default=1200, gt=0, validation_alias="LLM_MAX_TOKENS")
    reading_prompt_version: str = Field(default="reading-prompt-v1", validation_alias="READING_PROMPT_VERSION")

    @property
    def database_url_for_tests(self) -> PostgresDsn:
        """Return the dedicated test URL, never the application database URL."""
        if self.test_database_url is None:
            raise SettingsError("TEST_DATABASE_URL must be set when running tests.")
        return self.test_database_url


class TalismanSettings(BaseSettings):
    """Provider-only settings for the dependency-free Talisman endpoint.

    This intentionally excludes database fields so a recommendation request can
    use the configured provider even when database placeholders are present in
    a local development .env file.
    """

    model_config = SettingsConfigDict(env_file=DEFAULT_ENV_FILE, extra="ignore")

    reading_provider: Literal["mock", "openai_compatible"] = Field(
        default="mock", validation_alias="READING_PROVIDER"
    )
    llm_api_key: str | None = Field(default=None, validation_alias="LLM_API_KEY")
    llm_base_url: str = Field(
        default="https://api.deepseek.com/v1", validation_alias="LLM_BASE_URL"
    )
    llm_model: str = Field(default="deepseek-chat", validation_alias="LLM_MODEL")
    llm_timeout_seconds: float = Field(default=30.0, gt=0, validation_alias="LLM_TIMEOUT_SECONDS")
    llm_max_tokens: int = Field(default=1200, gt=0, validation_alias="LLM_MAX_TOKENS")
