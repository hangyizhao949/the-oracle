from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import PublicationStatus, ReviewStatus, SourceRelationshipType
from app.seed.cultural_batch_01a import seed_cultural_batch_01a
from app.seed.cultural_batch_02b import seed_cultural_batch_02b
from app.seed.cultural_batch_03b import seed_cultural_batch_03b
from app.seed.cultural_batch_04b import CULTURAL_BATCH_04B_VERSION, seed_cultural_batch_04b
from app.seed.cultural_knowledge_001 import seed_cultural_knowledge_001
from app.services.reading_engine import ReadingEngine


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _nordic(session: Session):
    tradition = session.scalar(select(Tradition).where(Tradition.code == "nordic-runes-mythology"))
    assert tradition is not None
    symbols = session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()
    cards = session.scalars(select(OracleCard).where(OracleCard.slug.in_([f"the-{symbol.slug}" for symbol in symbols]))).all()
    return tradition, symbols, cards


def test_imports_exactly_twelve_cards_symbols_and_editorial_content() -> None:
    with _session() as session:
        seed_cultural_batch_04b(session)
        _, symbols, cards = _nordic(session)
        assert len(symbols) == 12 and len(cards) == 12
        assert {card.name for card in cards} == {"The Wealth", "The Thorn", "The Ice", "The Harvest", "The Need", "The Sun", "The Rune-Winning", "The World Tree", "The Seeress", "The Thunderer", "The Counsel", "The Ravens"}
        for card in cards:
            assert {"card_essence", "light", "shadow", "guidance", "reflection_question", "core_themes", "secondary_themes", "editorial_classification"} <= set(card.interpretation_content)
            assert "oracle_verse" not in card.interpretation_content
            assert card.publication_status is PublicationStatus.DRAFT
        assert all(symbol.publication_status is PublicationStatus.DRAFT for symbol in symbols)


def test_verified_and_pending_provenance_are_scoped() -> None:
    with _session() as session:
        seed_cultural_batch_04b(session)
        sources = session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_04B_VERSION}:%"))).all()
        links = session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_([source.id for source in sources]))).all()
        assert len(sources) == 5 and len(links) == 12
        havamal = next(source for source in sources if source.citation_key.endswith("havamal-openbook"))
        pending = next(source for source in sources if source.citation_key.endswith("sigrdrifumal-openbook"))
        assert "stanzas 138–145" in havamal.claim_supported
        assert "collation" in pending.claim_supported and "pending" in pending.claim_supported
        assert all(link.relationship_type in (SourceRelationshipType.TRANSLATION_EVIDENCE, SourceRelationshipType.CONTEXTUAL_REFERENCE) for link in links)
        assert all("claim scope:" in (link.association_notes or "") and "unreviewed" in (link.association_notes or "") for link in links)
        harvest = session.scalar(select(Symbol).where(Symbol.slug == "harvest"))
        counsel = session.scalar(select(Symbol).where(Symbol.slug == "counsel"))
        assert harvest is not None and "Ger" in harvest.historical_context and "ár" in harvest.historical_context and "Jera" in harvest.historical_context
        assert counsel is not None and "oath-centered" in counsel.primary_source_meaning


def test_idempotency_preservation_and_publication_safety() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session); seed_cultural_knowledge_001(session); seed_cultural_batch_02b(session); seed_cultural_batch_03b(session)
        mountain = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain")); tarot = session.scalar(select(OracleCard).where(OracleCard.slug == "the-fool"))
        assert mountain is not None and tarot is not None
        mountain_content = mountain.interpretation_content.copy(); tarot_content = tarot.interpretation_content.copy()
        seed_cultural_batch_04b(session)
        source_ids = {source.id for source in session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_04B_VERSION}:%"))).all()}
        tradition, symbols, cards = _nordic(session)
        first = (len(symbols), len(cards), len(source_ids), len(session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_(source_ids))).all()), len(session.scalars(select(CardSymbol).where(CardSymbol.card_id.in_([card.id for card in cards]))).all()))
        seed_cultural_batch_04b(session)
        second = (len(session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()), len(session.scalars(select(OracleCard).where(OracleCard.slug.in_([f"the-{symbol.slug}" for symbol in symbols]))).all()), len(source_ids), len(session.scalars(select(SymbolSource).where(SymbolSource.source_id.in_(source_ids))).all()), len(session.scalars(select(CardSymbol).where(CardSymbol.card_id.in_([card.id for card in cards]))).all()))
        assert second == first
        assert mountain.interpretation_content == mountain_content and tarot.interpretation_content == tarot_content
        assert ReadingEngine._eligible_cards(session, tradition.id) == []


def test_reimport_does_not_overwrite_reviewed_records() -> None:
    with _session() as session:
        seed_cultural_batch_04b(session)
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-counsel")); symbol = session.scalar(select(Symbol).where(Symbol.slug == "counsel")); source = session.scalar(select(Source).where(Source.citation_key == f"{CULTURAL_BATCH_04B_VERSION}:sigrdrifumal-openbook"))
        assert card is not None and symbol is not None and source is not None
        card.publication_status = PublicationStatus.PUBLISHED; card.interpretation_content = {"card_essence":"reviewed","light":"x","shadow":"x","guidance":"x","reflection_question":"x","core_themes":["x"],"secondary_themes":["x"],"editorial_classification":{"status":"reviewed"}}
        symbol.publication_status = PublicationStatus.PUBLISHED; symbol.historical_evidence_review_status = ReviewStatus.REVIEWED; symbol.modern_interpretation_review_status = ReviewStatus.REVIEWED; symbol.historical_context = "reviewed"
        source.publication_status = PublicationStatus.PUBLISHED; source.evidence_review_status = ReviewStatus.REVIEWED; source.claim_supported = "reviewed"
        session.flush(); seed_cultural_batch_04b(session)
        assert card.interpretation_content["card_essence"] == "reviewed" and symbol.historical_context == "reviewed" and source.claim_supported == "reviewed"
