from __future__ import annotations

import uuid
import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import CheckConstraint, ForeignKeyConstraint, UniqueConstraint, create_engine, inspect, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from app.knowledge.releases import KNOWLEDGE_V1, validate_knowledge_version
from app.models.enums import ReadingStatus, SpreadPosition
from app.models.reading import Reading, ReadingCardDraw
from app.services.readings import ensure_draw_mutable, ensure_reading_mutable


def _column(model: type, name: str):
    return inspect(model).columns[name]


def test_knowledge_release_identifier_is_explicit_and_validated() -> None:
    assert KNOWLEDGE_V1 == "knowledge-v1"
    assert validate_knowledge_version(KNOWLEDGE_V1) == KNOWLEDGE_V1
    with pytest.raises(ValueError, match="unsupported knowledge release"):
        validate_knowledge_version("knowledge-v9")


def test_reading_has_version_metadata_and_lifecycle_status() -> None:
    assert isinstance(_column(Reading, "id").type, UUID)
    assert not _column(Reading, "knowledge_version").nullable
    assert _column(Reading, "prompt_version").nullable
    assert _column(Reading, "model_version").nullable
    assert _column(Reading, "status").type.enum_class is ReadingStatus
    assert Reading(knowledge_version=KNOWLEDGE_V1).status is ReadingStatus.IN_PROGRESS
    with pytest.raises(ValueError, match="unsupported knowledge release"):
        Reading(knowledge_version="knowledge-v9")


def test_reading_card_draw_has_required_snapshots_and_constraints() -> None:
    table = ReadingCardDraw.__table__
    assert isinstance(_column(ReadingCardDraw, "presentation_snapshot").type, JSONB)
    required = {
        "oracle_verse",
        "symbol_meaning",
        "personal_connection",
        "light",
        "shadow",
        "guidance",
        "reflection_question",
        "card_title_snapshot",
        "symbol_label_snapshot",
    }
    assert all(not _column(ReadingCardDraw, field).nullable for field in required)
    assert _column(ReadingCardDraw, "spread_position_code").type.enum_class is SpreadPosition
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_reading_card_draws_reading_draw_order"
        for constraint in table.constraints
    )
    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "ck_reading_card_draws_spread_position_code"
        for constraint in table.constraints
    )
    assert {fk.target_fullname for fk in table.foreign_keys} == {
        "readings.id",
        "oracle_cards.id",
        "traditions.id",
    }


def test_completed_rows_are_rejected_by_application_mutability_guards() -> None:
    reading = Reading(knowledge_version=KNOWLEDGE_V1, status=ReadingStatus.COMPLETED)
    draw = ReadingCardDraw(
        reading_id=reading.id or uuid.uuid4(),
        card_id=uuid.uuid4(),
        draw_order=0,
        spread_position_code=SpreadPosition.ROOT,
        status=ReadingStatus.COMPLETED,
        oracle_verse="verse",
        symbol_meaning="meaning",
        personal_connection="connection",
        light="light",
        shadow="shadow",
        guidance="guidance",
        reflection_question="question",
        card_title_snapshot="Card",
        symbol_label_snapshot="Symbol",
    )
    with pytest.raises(ValueError, match="completed reading is immutable"):
        ensure_reading_mutable(reading)
    with pytest.raises(ValueError, match="completed draw is immutable"):
        ensure_draw_mutable(draw)


def test_completed_parent_rejects_mutating_an_in_progress_draw() -> None:
    reading = Reading(knowledge_version=KNOWLEDGE_V1, status=ReadingStatus.COMPLETED)
    draw = ReadingCardDraw(
        reading=reading,
        card_id=uuid.uuid4(),
        draw_order=0,
        spread_position_code=SpreadPosition.ROOT,
        oracle_verse="verse",
        symbol_meaning="meaning",
        personal_connection="connection",
        light="light",
        shadow="shadow",
        guidance="guidance",
        reflection_question="question",
        card_title_snapshot="Card",
        symbol_label_snapshot="Symbol",
    )
    with pytest.raises(ValueError, match="completed reading is immutable"):
        ensure_draw_mutable(draw)


def test_detached_draw_cannot_pass_mutability_guard_without_parent_verification() -> None:
    draw = ReadingCardDraw(
        reading_id=uuid.uuid4(),
        card_id=uuid.uuid4(),
        draw_order=0,
        spread_position_code=SpreadPosition.ROOT,
        oracle_verse="verse",
        symbol_meaning="meaning",
        personal_connection="connection",
        light="light",
        shadow="shadow",
        guidance="guidance",
        reflection_question="question",
        card_title_snapshot="Card",
        symbol_label_snapshot="Symbol",
    )
    with pytest.raises(ValueError, match="parent reading must be loaded"):
        ensure_draw_mutable(draw)


def test_postgres_trigger_rejects_insert_under_completed_parent() -> None:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if database_url is None:
        pytest.skip("TEST_DATABASE_URL is not configured")
    parsed = make_url(database_url)
    if parsed.database is None or not (
        parsed.database == "test" or parsed.database.endswith("_test")
    ):
        pytest.skip("TEST_DATABASE_URL is not clearly test-only")

    backend_root = Path(__file__).resolve().parents[2]
    config = Config(str(backend_root / "alembic.ini"), config_args={"here": str(backend_root)})
    config.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(config, "head")

    engine = create_engine(database_url)
    reading_id = uuid.uuid4()
    card_id = uuid.uuid4()
    draw_id = uuid.uuid4()
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text("INSERT INTO oracle_cards (id, slug, name) VALUES (:id, :slug, :name)"),
                {"id": card_id, "slug": f"test-{card_id}", "name": "Test"},
            )
            connection.execute(
                text("INSERT INTO readings (id, knowledge_version, status) VALUES (:id, 'knowledge-v1', 'completed')"),
                {"id": reading_id},
            )
            with pytest.raises(DBAPIError, match="completed reading is immutable"):
                with connection.begin_nested():
                    connection.execute(
                        text(
                            "INSERT INTO reading_card_draws "
                            "(id, reading_id, card_id, draw_order, spread_position_code, "
                            "oracle_verse, symbol_meaning, personal_connection, light, shadow, guidance, "
                            "reflection_question, card_title_snapshot, symbol_label_snapshot) "
                            "VALUES (:id, :reading_id, :card_id, 0, 'root', 'v', 'm', 'p', 'l', 's', 'g', 'q', 'c', 's')"
                        ),
                        {"id": draw_id, "reading_id": reading_id, "card_id": card_id},
                    )
        finally:
            transaction.rollback()
