"""Contract tests for the conservative knowledge-v1 seed."""

from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import (
    CardRole,
    HistoricalNameType,
    PublicationStatus,
    ReviewStatus,
    SourceRelationshipType,
)
from app.seed.knowledge import seed_knowledge


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def test_seed_contains_only_three_symbols_and_one_primary_card() -> None:
    with _session() as session:
        seed_knowledge(session)

        symbols = session.scalars(select(Symbol).order_by(Symbol.slug)).all()
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))

        assert {(symbol.slug, symbol.canonical_name) for symbol in symbols} == {
            ("gen", "Gen — 艮 — Hexagram 52"),
            ("raidho", "Raidho — ᚱ"),
            ("solve-et-coagula", "Solve et Coagula"),
        }
        assert card is not None
        assert card.name == "The Mountain"
        assert card.subtitle == "The Wisdom of Stillness"
        assert card.publication_status is PublicationStatus.DRAFT
        assert len(card.card_symbols) == 1
        assert CardRole(card.card_symbols[0].role) is CardRole.PRIMARY
        assert card.card_symbols[0].symbol.slug == "gen"


def test_seed_is_conservative_and_does_not_publish_or_claim_unreviewed_evidence() -> None:
    with _session() as session:
        seed_knowledge(session)

        symbols = session.scalars(select(Symbol)).all()
        sources = session.scalars(select(Source)).all()

        assert len(sources) == 3
        assert all(symbol.publication_status is PublicationStatus.DRAFT for symbol in symbols)
        assert all(
            symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED
            and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED
            for symbol in symbols
        )
        assert all(source.evidence_review_status is ReviewStatus.UNREVIEWED for source in sources)
        assert all(source.publication_status is PublicationStatus.DRAFT for source in sources)
        assert all(
            source.source_url is None
            and source.author is None
            and source.publication_year is None
            and source.original_title is None
            and source.translator_or_editor is None
            for source in sources
        )
        assert all("pending" in source.claim_supported.lower() for source in sources)
        assert all(
            symbol.original_name is None
            and symbol.translated_name is None
            and symbol.translation_notes is None
            for symbol in symbols
        )

        raidho = next(symbol for symbol in symbols if symbol.slug == "raidho")
        assert raidho.historical_name_status is HistoricalNameType.MODERN_RECONSTRUCTION
        assert "modern reconstruction" in raidho.historical_context.lower()
        assert "modern reconstruction" in (raidho.modern_interpretation or "").lower()

        assert "oracle_verse" not in OracleCard.__table__.columns


def test_seed_is_idempotent_when_run_twice() -> None:
    with _session() as session:
        seed_knowledge(session)
        first_counts = {
            table.name: len(session.execute(select(table)).all())
            for table in (Tradition.__table__, Source.__table__, Symbol.__table__, OracleCard.__table__, CardSymbol.__table__)
        }

        seed_knowledge(session)

        second_counts = {
            table.name: len(session.execute(select(table)).all())
            for table in (Tradition.__table__, Source.__table__, Symbol.__table__, OracleCard.__table__, CardSymbol.__table__)
        }
        assert second_counts == first_counts


def test_each_seed_source_is_associated_once_without_orphans() -> None:
    with _session() as session:
        seed_knowledge(session)

        symbols = session.scalars(select(Symbol)).all()
        associations = session.scalars(select(SymbolSource)).all()
        sources = session.scalars(select(Source)).all()

        assert len(associations) == len(symbols) == len(sources) == 3
        assert {association.symbol_id for association in associations} == {
            symbol.id for symbol in symbols
        }
        assert {association.source_id for association in associations} == {
            source.id for source in sources
        }
        assert all(
            association.relationship_type is SourceRelationshipType.CONTEXTUAL_REFERENCE
            for association in associations
            if association.symbol.slug in {"gen", "solve-et-coagula"}
        )
        raidho = next(
            association for association in associations if association.symbol.slug == "raidho"
        )
        assert raidho.relationship_type is SourceRelationshipType.MODERN_INTERPRETATION
