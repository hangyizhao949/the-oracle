from __future__ import annotations

import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.models.enums import (
    CardRole,
    HistoricalNameType,
    PublicationStatus,
    ReviewStatus,
    SourceRelationshipType,
    SourceType,
)
from app.models.oracle_card import CardSymbol, OracleCard
from app.models.reading import Reading
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition
from app.providers.mock import MockReadingProvider
from app.schemas.readings import ProviderReadingOutput, ReadingCreateRequest
from app.services.reading_engine import ReadingEngine, reading_response
from app.services.reading_engine import InsufficientEligibleCards, InvalidTraditionSelection, ProviderGenerationError


@pytest.fixture()
def db_session() -> Session:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    engine = create_engine(url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    from alembic import command
    from alembic.config import Config
    from pathlib import Path

    backend_root = Path(__file__).resolve().parents[2]
    config = Config(str(backend_root / "alembic.ini"), config_args={"here": str(backend_root)})
    config.set_main_option("sqlalchemy.url", url)
    command.upgrade(config, "head")
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        yield session


def _fixture_knowledge(session: Session) -> list[Tradition]:
    traditions = [Tradition(code="north-test", name="North Test"), Tradition(code="south-test", name="South Test")]
    session.add_all(traditions)
    session.flush()
    for tradition in traditions:
        for index in range(2):
            symbol = Symbol(
                tradition_id=tradition.id,
                slug=f"symbol-{tradition.code}-{index}",
                canonical_name=f"Symbol {tradition.code} {index}",
                category="test",
                historical_context="Fixture historical context.",
                primary_source_meaning="Fixture source meaning.",
                misuse_constraints="Do not generalize beyond this fixture.",
                historical_name_status=HistoricalNameType.UNCERTAIN,
                modern_interpretation="Fixture modern interpretation.",
                historical_evidence_review_status=ReviewStatus.REVIEWED,
                modern_interpretation_review_status=ReviewStatus.REVIEWED,
                publication_status=PublicationStatus.PUBLISHED,
            )
            source = Source(
                citation_key=f"fixture-{tradition.code}-{index}",
                source_type=SourceType.SCHOLARLY,
                title="Fixture source record",
                claim_supported="Fixture-only claim; not a cultural citation.",
                evidence_review_status=ReviewStatus.REVIEWED,
                publication_status=PublicationStatus.PUBLISHED,
            )
            card = OracleCard(
                slug=f"card-{tradition.code}-{index}",
                name=f"Card {tradition.code} {index}",
                interpretation_content={
                    "card_essence": "Fixture card essence.",
                    "light": "Fixture light.",
                    "shadow": "Fixture shadow.",
                    "guidance": "Fixture guidance.",
                    "reflection_question": "Fixture question?",
                    "core_themes": ["Fixture"],
                    "secondary_themes": ["Context"],
                    "editorial_classification": {"status": "fixture"},
                },
                publication_status=PublicationStatus.PUBLISHED,
            )
            session.add_all([symbol, source, card])
            session.flush()
            session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
            session.add(SymbolSource(symbol_id=symbol.id, source_id=source.id, relationship_type=SourceRelationshipType.HISTORICAL_EVIDENCE))
    session.commit()
    return traditions


def test_engine_draw_again_preserves_original_and_snapshots_verified_evidence(db_session: Session) -> None:
    traditions = _fixture_knowledge(db_session)
    engine = ReadingEngine(MockReadingProvider())
    request = ReadingCreateRequest(
        question="How can I pay attention?",
        mode="choose_traditions",
        tradition_ids=[traditions[0].id, traditions[1].id],
    )

    original = engine.create(db_session, request)
    original_response = reading_response(engine.load(db_session, original.id))
    redrawn = engine.draw_again(db_session, original.id)
    redrawn_response = reading_response(engine.load(db_session, redrawn.id))

    assert original.id != redrawn.id
    assert original_response == reading_response(engine.load(db_session, original.id))
    assert [card.position.value for card in original_response.cards] == ["root", "veil", "way"]
    assert {card.contributing_tradition_id for card in original_response.cards} == {traditions[0].id, traditions[1].id}
    evidence_states = {
        draw.presentation_snapshot["historical_evidence"]["verified"]
        for draw in engine.load(db_session, original.id).draws
    }
    assert evidence_states == {True}
    assert len(redrawn_response.cards) == 3


def test_engine_rejects_invalid_or_empty_tradition_pools(db_session: Session) -> None:
    traditions = _fixture_knowledge(db_session)
    empty = Tradition(code="empty-test", name="Empty Test")
    db_session.add(empty)
    db_session.commit()
    engine = ReadingEngine(MockReadingProvider())

    with pytest.raises(InvalidTraditionSelection):
        engine.create(
            db_session,
            ReadingCreateRequest(question="x", mode="choose_traditions", tradition_ids=[uuid4()]),
        )
    with pytest.raises(InsufficientEligibleCards):
        engine.create(
            db_session,
            ReadingCreateRequest(question="x", mode="choose_traditions", tradition_ids=[empty.id]),
        )


class _FailingProvider:
    name = "fixture"
    version = "fixture-v1"

    def generate(self, question: str, cards: list) -> object:
        raise TimeoutError("simulated provider timeout")


class _ReorderingProvider:
    name = "fixture"
    version = "fixture-v1"

    def generate(self, question: str, cards: list) -> ProviderReadingOutput:
        output = MockReadingProvider().generate(question, cards)
        return ProviderReadingOutput(cards=list(reversed(output.cards)), overall_reading=output.overall_reading)


def test_provider_failure_persists_no_partial_reading(db_session: Session) -> None:
    traditions = _fixture_knowledge(db_session)
    engine = ReadingEngine(_FailingProvider())
    request = ReadingCreateRequest(
        question="Will this be saved?",
        mode="choose_traditions",
        tradition_ids=[traditions[0].id, traditions[1].id],
    )

    with pytest.raises(ProviderGenerationError):
        engine.create(db_session, request)

    assert db_session.scalar(select(func.count()).select_from(Reading)) == 0


def test_provider_cannot_replace_or_reorder_selected_cards(db_session: Session) -> None:
    traditions = _fixture_knowledge(db_session)
    engine = ReadingEngine(_ReorderingProvider())
    request = ReadingCreateRequest(
        question="Keep the selected cards",
        mode="choose_traditions",
        tradition_ids=[traditions[0].id, traditions[1].id],
    )

    with pytest.raises(ProviderGenerationError):
        engine.create(db_session, request)

    assert db_session.scalar(select(func.count()).select_from(Reading)) == 0


def test_oracle_decide_ignores_traditions_without_eligible_cards(db_session: Session) -> None:
    traditions = _fixture_knowledge(db_session)
    for card in db_session.scalars(select(OracleCard).where(OracleCard.slug.like("card-south-test-%"))):
        card.publication_status = PublicationStatus.DRAFT
    db_session.flush()

    request = ReadingCreateRequest(question="A balanced question", mode="oracle_decide")
    selected = ReadingEngine(MockReadingProvider())._select_traditions(db_session, request, None)

    assert [tradition.id for tradition in selected] == [traditions[0].id]
