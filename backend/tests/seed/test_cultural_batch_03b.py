from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import PublicationStatus, ReviewStatus
from app.seed.cultural_batch_01a import seed_cultural_batch_01a
from app.seed.cultural_batch_02b import seed_cultural_batch_02b
from app.seed.cultural_batch_03b import CULTURAL_BATCH_03B_VERSION, seed_cultural_batch_03b
from app.seed.cultural_knowledge_001 import seed_cultural_knowledge_001
from app.services.reading_engine import ReadingEngine


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _tarot(session: Session) -> tuple[Tradition, list[Symbol], list[OracleCard]]:
    tradition = session.scalar(select(Tradition).where(Tradition.code == "tarot"))
    assert tradition is not None
    symbols = session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()
    cards = session.scalars(select(OracleCard).where(OracleCard.slug.in_([f"the-{symbol.slug}" for symbol in symbols]))).all()
    return tradition, symbols, cards


def test_imports_exactly_twelve_tarot_cards_and_symbols_with_editorial_content() -> None:
    with _session() as session:
        seed_cultural_batch_03b(session)
        _, symbols, cards = _tarot(session)
        assert len(symbols) == 12
        assert len(cards) == 12
        assert {card.name for card in cards} == {
            "The Fool", "The Magician", "The High Priestess", "The Empress", "The Lovers", "The Chariot",
            "Justice", "The Hermit", "Death", "The Star", "The Moon", "The World",
        }
        for card in cards:
            assert {"card_essence", "light", "shadow", "guidance", "reflection_question", "core_themes", "secondary_themes", "editorial_classification"} <= set(card.interpretation_content)
            assert "oracle_verse" not in card.interpretation_content
            assert card.publication_status is PublicationStatus.DRAFT
        assert all(symbol.publication_status is PublicationStatus.DRAFT for symbol in symbols)


def test_sources_scope_pending_and_contextual_evidence_without_promotion() -> None:
    with _session() as session:
        seed_cultural_batch_03b(session)
        sources = session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_03B_VERSION}:%"))).all()
        source_ids = {source.id for source in sources}
        links = session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_(source_ids))).all()
        assert len(sources) == 2
        assert len(links) == 24
        assert all(source.evidence_review_status is ReviewStatus.UNREVIEWED and source.publication_status is PublicationStatus.DRAFT for source in sources)
        vam = next(source for source in sources if source.citation_key.endswith("vam-tarot-history"))
        morgan = next(source for source in sources if source.citation_key.endswith("morgan-visconti-pending"))
        assert "does not verify every card-level claim" in vam.claim_supported
        assert "direct object-level verification was unavailable" in morgan.claim_supported
        assert all("claim scope:" in (link.association_notes or "") and "unreviewed" in (link.association_notes or "") for link in links)


def test_import_is_idempotent_and_preserves_existing_batches() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        seed_cultural_knowledge_001(session)
        seed_cultural_batch_02b(session)
        mountain = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
        emerald = session.scalar(select(OracleCard).where(OracleCard.slug == "the-emerald-tablet"))
        assert mountain is not None and emerald is not None
        mountain_content = mountain.interpretation_content.copy()
        emerald_content = emerald.interpretation_content.copy()
        seed_cultural_batch_03b(session)
        first = {table.name: len(session.execute(select(table)).all()) for table in (Source.__table__, Symbol.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        seed_cultural_batch_03b(session)
        second = {table.name: len(session.execute(select(table)).all()) for table in (Source.__table__, Symbol.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        assert second == first
        assert mountain.interpretation_content == mountain_content
        assert emerald.interpretation_content == emerald_content


def test_reimport_does_not_overwrite_reviewed_tarot_content() -> None:
    with _session() as session:
        seed_cultural_batch_03b(session)
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-moon"))
        symbol = session.scalar(select(Symbol).where(Symbol.slug == "moon"))
        source = session.scalar(select(Source).where(Source.citation_key == f"{CULTURAL_BATCH_03B_VERSION}:vam-tarot-history"))
        assert card is not None and symbol is not None and source is not None
        card.publication_status = PublicationStatus.PUBLISHED
        card.interpretation_content = {"card_essence": "reviewed", "light": "x", "shadow": "x", "guidance": "x", "reflection_question": "x", "core_themes": ["x"], "secondary_themes": ["x"], "editorial_classification": {"status": "reviewed"}}
        symbol.publication_status = PublicationStatus.PUBLISHED
        symbol.historical_evidence_review_status = ReviewStatus.REVIEWED
        symbol.modern_interpretation_review_status = ReviewStatus.REVIEWED
        symbol.historical_context = "reviewed symbol"
        source.publication_status = PublicationStatus.PUBLISHED
        source.evidence_review_status = ReviewStatus.REVIEWED
        source.claim_supported = "reviewed source"
        session.flush()
        seed_cultural_batch_03b(session)
        assert card.interpretation_content["card_essence"] == "reviewed"
        assert symbol.historical_context == "reviewed symbol"
        assert source.claim_supported == "reviewed source"


def test_draft_tarot_cards_are_excluded_from_production_eligibility() -> None:
    with _session() as session:
        seed_cultural_batch_03b(session)
        tradition = session.scalar(select(Tradition).where(Tradition.code == "tarot"))
        assert tradition is not None
        assert ReadingEngine._eligible_cards(session, tradition.id) == []
