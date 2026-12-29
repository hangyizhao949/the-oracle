from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import PublicationStatus, ReviewStatus
from app.seed.cultural_batch_05b import CULTURAL_BATCH_05B_VERSION, seed_cultural_batch_05b
from app.seed.cultural_batch_01a import seed_cultural_batch_01a
from app.seed.cultural_batch_02b import seed_cultural_batch_02b
from app.seed.cultural_batch_03b import seed_cultural_batch_03b
from app.seed.cultural_batch_04b import seed_cultural_batch_04b
from app.seed.cultural_knowledge_001 import seed_cultural_knowledge_001
from app.services.reading_engine import ReadingEngine


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _astrology(session: Session):
    tradition = session.scalar(select(Tradition).where(Tradition.code == "western-astrology"))
    assert tradition is not None
    symbols = session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()
    cards = session.scalars(select(OracleCard).where(OracleCard.slug.like("western-astrology-the-%"))).all()
    return tradition, symbols, cards


def test_imports_exactly_twelve_cards_symbols_and_editorial_content() -> None:
    with _session() as session:
        seed_cultural_batch_05b(session)
        _, symbols, cards = _astrology(session)
        assert len(symbols) == len(cards) == 12
        assert {card.name for card in cards} == {
            "The Sun", "The Moon", "The Wanderer", "The Benefic", "The Boundary",
            "The Ram", "The Twins", "The Scales", "The Sea Goat", "The Ascendant",
            "The Tenth Place", "The Opposition",
        }
        assert len(session.scalars(select(CardSymbol).where(CardSymbol.card_id.in_([card.id for card in cards]))).all()) == 12
        for card in cards:
            assert {"card_essence", "light", "shadow", "guidance", "reflection_question", "core_themes", "secondary_themes", "editorial_classification"} <= set(card.interpretation_content)
            assert "oracle_verse" not in card.interpretation_content
            assert card.publication_status is PublicationStatus.DRAFT
        assert all(symbol.publication_status is PublicationStatus.DRAFT for symbol in symbols)


def test_provenance_scopes_tenth_place_and_benefic_layers() -> None:
    with _session() as session:
        seed_cultural_batch_05b(session)
        sources = session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_05B_VERSION}:%"))).all()
        links = session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_([source.id for source in sources]))).all()
        assert len(sources) == 1 and len(links) == 12
        ptolemy = next(source for source in sources if source.citation_key.endswith("ptolemy-tetrabiblos"))
        assert "I.4–7" in ptolemy.claim_supported and "III.2" in ptolemy.claim_supported
        benefic_link = next(link for link in links if link.symbol.slug == "benefic")
        assert "pending" in (benefic_link.association_notes or "") and "Venus/Jupiter" in (benefic_link.association_notes or "")
        assert all(source.publication_status is PublicationStatus.DRAFT and source.evidence_review_status is ReviewStatus.UNREVIEWED for source in sources)
        assert all("claim scope:" in (link.association_notes or "") and "unreviewed" in (link.association_notes or "") for link in links)
        tenth = session.scalar(select(Symbol).where(Symbol.slug == "tenth-place"))
        benefic = session.scalar(select(Symbol).where(Symbol.slug == "benefic"))
        assert tenth is not None and "Midheaven" in tenth.historical_context and "coincide or differ" in tenth.historical_context
        assert benefic is not None and "lesser benefic" in benefic.historical_context and "greater benefic" in benefic.historical_context


def test_cross_tradition_sun_collision_and_previous_data_are_preserved() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session); seed_cultural_knowledge_001(session); seed_cultural_batch_02b(session); seed_cultural_batch_03b(session); seed_cultural_batch_04b(session)
        nordic = session.scalar(select(Tradition).where(Tradition.code == "nordic-runes-mythology"))
        nordic_sun = session.scalar(select(Symbol).where(Symbol.tradition_id == nordic.id, Symbol.slug == "sun"))
        nordic_card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-sun"))
        assert nordic_sun is not None and nordic_card is not None
        original = (nordic_sun.id, nordic_card.id, nordic_card.interpretation_content.copy())
        seed_cultural_batch_05b(session)
        astrology_sun = session.scalar(select(OracleCard).where(OracleCard.slug == "western-astrology-the-sun"))
        assert astrology_sun is not None and astrology_sun.name == "The Sun"
        assert (nordic_sun.id, nordic_card.id, nordic_card.interpretation_content) == original


def test_reimport_is_idempotent_and_excludes_draft_cards() -> None:
    with _session() as session:
        seed_cultural_batch_05b(session)
        tradition, symbols, cards = _astrology(session)
        source_ids = {source.id for source in session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_05B_VERSION}:%"))).all()}
        first = (len(symbols), len(cards), len(source_ids), len(session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_(source_ids))).all()), len(session.scalars(select(CardSymbol).where(CardSymbol.card_id.in_([card.id for card in cards]))).all()))
        seed_cultural_batch_05b(session)
        second = (len(session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()), len(session.scalars(select(OracleCard).where(OracleCard.slug.like("western-astrology-the-%"))).all()), len(source_ids), len(session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_(source_ids))).all()), len(session.scalars(select(CardSymbol).where(CardSymbol.card_id.in_([card.id for card in cards]))).all()))
        assert second == first
        assert ReadingEngine._eligible_cards(session, tradition.id) == []


def test_reimport_does_not_overwrite_reviewed_records() -> None:
    with _session() as session:
        seed_cultural_batch_05b(session)
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "western-astrology-the-tenth-place"))
        symbol = session.scalar(select(Symbol).where(Symbol.slug == "tenth-place"))
        source = session.scalar(select(Source).where(Source.citation_key == f"{CULTURAL_BATCH_05B_VERSION}:ptolemy-tetrabiblos"))
        assert card is not None and symbol is not None and source is not None
        card.publication_status = PublicationStatus.PUBLISHED
        card.interpretation_content = {"card_essence": "reviewed", "light": "x", "shadow": "x", "guidance": "x", "reflection_question": "x", "core_themes": ["x"], "secondary_themes": ["x"], "editorial_classification": {"status": "reviewed"}}
        symbol.publication_status = PublicationStatus.PUBLISHED; symbol.historical_evidence_review_status = ReviewStatus.REVIEWED; symbol.modern_interpretation_review_status = ReviewStatus.REVIEWED; symbol.historical_context = "reviewed"
        source.publication_status = PublicationStatus.PUBLISHED; source.evidence_review_status = ReviewStatus.REVIEWED; source.claim_supported = "reviewed"
        session.flush(); seed_cultural_batch_05b(session)
        assert card.interpretation_content["card_essence"] == "reviewed" and symbol.historical_context == "reviewed" and source.claim_supported == "reviewed"
