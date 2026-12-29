from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError
from pydantic_settings import SettingsError

from app.core.config import DEFAULT_ENV_FILE, Settings


def test_settings_default_env_file_is_at_repository_root() -> None:
    assert DEFAULT_ENV_FILE == Path(__file__).resolve().parents[2] / ".env"
    assert Settings.model_config["env_file"] == DEFAULT_ENV_FILE


def test_settings_load_from_provided_env_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    env_file = tmp_path / ".env"
    database_url = "postgresql+psycopg://oracle:example-password@localhost:5432/oracle"
    monkeypatch.delenv("DATABASE_URL", raising=False)
    env_file.write_text(f"DATABASE_URL={database_url}\n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert str(settings.database_url) == database_url


def test_settings_require_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError, match="DATABASE_URL"):
        Settings(_env_file=None)


def test_settings_accept_supplied_postgresql_url(monkeypatch: pytest.MonkeyPatch) -> None:
    database_url = "postgresql+psycopg://oracle:example-password@localhost:5432/oracle"
    monkeypatch.setenv("DATABASE_URL", database_url)

    settings = Settings(_env_file=None)

    assert str(settings.database_url) == database_url


def test_test_database_url_is_used_instead_of_development_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    development_url = "postgresql+psycopg://oracle:example-password@localhost:5432/oracle"
    test_url = "postgresql+psycopg://oracle:example-password@localhost:5432/oracle_test"
    monkeypatch.setenv("DATABASE_URL", development_url)
    monkeypatch.setenv("TEST_DATABASE_URL", test_url)

    settings = Settings(_env_file=None)

    assert str(settings.database_url_for_tests) == test_url


def test_test_database_url_has_clear_error_when_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://oracle:secret@localhost:5432/oracle"
    )
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)

    with pytest.raises(SettingsError, match="TEST_DATABASE_URL"):
        _ = Settings(_env_file=None).database_url_for_tests


def test_reading_provider_defaults_to_mock_without_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://oracle:example-password@localhost:5432/oracle")
    for name in ("READING_PROVIDER", "LLM_API_KEY"):
        monkeypatch.delenv(name, raising=False)

    settings = Settings(_env_file=None)

    assert settings.reading_provider == "mock"
    assert settings.llm_api_key is None


def test_openai_compatible_settings_are_configurable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://oracle:example-password@localhost:5432/oracle")
    monkeypatch.setenv("READING_PROVIDER", "openai_compatible")
    monkeypatch.setenv("LLM_API_KEY", "test-only")
    monkeypatch.setenv("LLM_BASE_URL", "https://example.invalid/v1")
    monkeypatch.setenv("LLM_MODEL", "fixture-model")
    monkeypatch.setenv("LLM_TIMEOUT_SECONDS", "7")
    monkeypatch.setenv("LLM_MAX_TOKENS", "900")
    monkeypatch.setenv("READING_PROMPT_VERSION", "fixture-prompt-v2")

    settings = Settings(_env_file=None)

    assert settings.reading_provider == "openai_compatible"
    assert settings.llm_model == "fixture-model"
    assert settings.llm_timeout_seconds == 7
    assert settings.llm_max_tokens == 900
    assert settings.reading_prompt_version == "fixture-prompt-v2"
