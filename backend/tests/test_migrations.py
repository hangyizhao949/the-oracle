"""Baseline health and migration checks."""

from __future__ import annotations

import os
import sys
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.main import app


BACKEND_ROOT = Path(__file__).resolve().parents[1]


def _alembic_config() -> Config:
    return Config(
        str(BACKEND_ROOT / "alembic.ini"),
        config_args={"here": str(BACKEND_ROOT)},
    )


def _render_migration_sql(revision: str) -> str:
    config = _alembic_config()
    config.set_main_option("sqlalchemy.url", "postgresql+psycopg://localhost/oracle_test")
    buffer = StringIO()
    config.output_buffer = buffer
    command.upgrade(config, revision, sql=True)
    return buffer.getvalue()


def _render_downgrade_sql(revision_range: str) -> str:
    config = _alembic_config()
    config.set_main_option("sqlalchemy.url", "postgresql+psycopg://localhost/oracle_test")
    buffer = StringIO()
    config.output_buffer = buffer
    command.downgrade(config, revision_range, sql=True)
    return buffer.getvalue()


def test_core_knowledge_revision_follows_baseline() -> None:
    config = _alembic_config()
    script = ScriptDirectory.from_config(config)
    revision = script.get_revision("0002_core_knowledge")

    assert revision is not None
    assert revision.down_revision == "0001_baseline"


def test_relationships_revision_follows_core_knowledge() -> None:
    config = _alembic_config()
    script = ScriptDirectory.from_config(config)
    revision = script.get_revision("0003_relationships")

    assert revision is not None
    assert revision.down_revision == "0002_core_knowledge"


def test_readings_revision_follows_cards() -> None:
    config = _alembic_config()
    script = ScriptDirectory.from_config(config)
    revision = script.get_revision("0005_readings")

    assert revision is not None
    assert revision.down_revision == "0004_cards"


def test_cultural_content_revision_follows_mock_reading_engine() -> None:
    config = _alembic_config()
    script = ScriptDirectory.from_config(config)
    revision = script.get_revision("0007_cultural_knowledge_content")

    assert revision is not None
    assert revision.down_revision == "0006_mock_reading_engine"


def test_readings_upgrade_sql_contains_release_snapshots_and_immutability_guard() -> None:
    sql = _render_migration_sql("head")

    for table in ("readings", "reading_card_draws"):
        assert f"CREATE TABLE {table}" in sql
    for value in ("'knowledge-v1'", "'root'", "'veil'", "'way'"):
        assert value in sql
    for object_name in (
        "prevent_completed_reading_mutation",
        "readings_completed_immutable",
        "reading_card_draws_completed_immutable",
    ):
        assert object_name in sql
    assert "BEFORE INSERT OR UPDATE OR DELETE ON reading_card_draws" in sql
    assert "SELECT status INTO parent_status FROM readings" in sql
    assert "WHERE id = OLD.reading_id" in sql
    assert "WHERE id = NEW.reading_id" in sql
    assert "TG_OP IN ('DELETE', 'UPDATE')" in sql
    assert "TG_OP IN ('INSERT', 'UPDATE')" in sql


def test_cultural_content_upgrade_sql_adds_nullable_jsonb_field() -> None:
    sql = _render_migration_sql("head")

    assert "ALTER TABLE oracle_cards ADD COLUMN interpretation_content JSONB" in sql


def test_relationships_upgrade_sql_contains_required_schema() -> None:
    sql = _render_migration_sql("head")

    for table in (
        "interpretation_dimensions",
        "symbol_dimensions",
        "symbol_sources",
        "symbol_relationships",
    ):
        assert f"CREATE TABLE {table}" in sql
    for enum_value in (
        "'primary'",
        "'historical_evidence'",
        "'translation_evidence'",
        "'modern_interpretation'",
        "'contextual_reference'",
    ):
        assert enum_value in sql
    assert "uq_interpretation_dimensions_code UNIQUE (code)" in sql
    assert "ck_symbol_relationships_distinct_symbols CHECK (source_symbol_id <> target_symbol_id)" in sql
    assert "ck_symbol_relationships_historical_evidence" in sql
    assert "uq_symbol_relationships_typed_relation UNIQUE (source_symbol_id, target_symbol_id, relationship_type)" in sql


def test_core_knowledge_upgrade_sql_contains_required_schema() -> None:
    sql = _render_migration_sql("head")

    for table in ("traditions", "sources", "symbols"):
        assert f"CREATE TABLE {table}" in sql
    for enum_value in ("'primary'", "'unreviewed'", "'historically_attested'"):
        assert enum_value in sql
    assert "CONSTRAINT uq_traditions_code UNIQUE (code)" in sql
    assert "CONSTRAINT uq_sources_citation_key UNIQUE (citation_key)" in sql
    assert "CONSTRAINT uq_symbols_tradition_slug UNIQUE (tradition_id, slug)" in sql
    assert "ck_symbols_confidence_range CHECK (confidence >= 0 AND confidence <= 1)" in sql


def test_core_knowledge_downgrade_sql_removes_tables_and_enum_types() -> None:
    sql = _render_downgrade_sql("head:base")

    for table in ("symbols", "sources", "traditions"):
        assert f"DROP TABLE {table}" in sql
    for enum_type in (
        "historical_name_type",
        "publication_status",
        "review_status",
        "source_type",
    ):
        assert f"DROP TYPE {enum_type}" in sql


def test_health_returns_ok_without_exposing_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://oracle:example-password@localhost:5432/oracle"
    )

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert "example-password" not in response.text
    assert "postgresql" not in response.text


def test_alembic_upgrades_empty_test_database_to_head() -> None:
    _upgrade_empty_test_database()


@pytest.mark.parametrize(
    ("database_url", "test_database_url", "message"),
    [
        (
            None,
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle_test",
            "DATABASE_URL",
        ),
        (
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle_test",
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle_test",
            "must differ",
        ),
        (
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle",
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle",
            "must differ",
        ),
        (
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle",
            "postgresql+psycopg://oracle:example-password@localhost:5432/oracle_staging",
            "test-only database",
        ),
    ],
)
def test_migration_reset_rejects_unsafe_urls_before_creating_an_engine(
    monkeypatch: pytest.MonkeyPatch,
    database_url: str | None,
    test_database_url: str,
    message: str,
) -> None:
    if database_url is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("TEST_DATABASE_URL", test_database_url)
    engine_factory = Mock()
    monkeypatch.setattr(sys.modules[__name__], "create_engine", engine_factory)

    with pytest.raises(RuntimeError, match=message):
        _upgrade_empty_test_database()

    engine_factory.assert_not_called()


def _upgrade_empty_test_database() -> None:
    test_database_url = os.environ.get("TEST_DATABASE_URL")
    if test_database_url is None:
        pytest.skip("TEST_DATABASE_URL is not configured; skipping PostgreSQL migration test.")
    database_url = os.environ.get("DATABASE_URL")
    if database_url is None:
        raise RuntimeError("DATABASE_URL must be configured before resetting the test database.")

    test_url = make_url(test_database_url)
    if make_url(database_url) == test_url:
        raise RuntimeError("TEST_DATABASE_URL must differ from DATABASE_URL.")
    if test_url.database is None or not (
        test_url.database == "test" or test_url.database.endswith("_test")
    ):
        raise RuntimeError("TEST_DATABASE_URL must target a clearly test-only database.")

    engine = create_engine(test_database_url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))

    config = _alembic_config()
    config.set_main_option("sqlalchemy.url", test_database_url)
    command.upgrade(config, "head")

    with engine.connect() as connection:
        revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()

    assert revision == "0007_cultural_knowledge_content"
