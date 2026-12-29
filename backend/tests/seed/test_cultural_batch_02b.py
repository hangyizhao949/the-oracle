from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import PublicationStatus, ReviewStatus, SourceRelationshipType
from app.seed.cultural_batch_01a import seed_cultural_batch_01a
from app.seed.cultural_knowledge_001 import seed_cultural_knowledge_001
from app.seed.cultural_batch_02b import CULTURAL_BATCH_02B_VERSION, seed_cultural_batch_02b


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def test_batch_imports_exactly_twelve_alchemy_cards_and_preserves_iching() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        seed_cultural_knowledge_001(session)
        mountain = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
        seed_cultural_batch_02b(session)

        tradition = session.scalar(select(Tradition).where(Tradition.code == "alchemy-hermetic"))
        assert tradition is not None
        symbols = session.scalars(select(Symbol).where(Symbol.tradition_id == tradition.id)).all()
        assert len([symbol for symbol in symbols if symbol.slug != "solve-et-coagula"]) == 12
        cards = session.scalars(select(OracleCard).where(OracleCard.slug.like("the-%"))).all()
        assert len([card for card in cards if card.slug != "the-mountain"]) == 12
        assert mountain is not None
        assert mountain.interpretation_content["card_essence"].startswith("Not every moment asks you")


def test_batch_preserves_editorial_fields_and_provenance_boundaries() -> None:
    with _session() as session:
        seed_cultural_batch_02b(session)
        emerald = session.scalar(select(OracleCard).where(OracleCard.slug == "the-emerald-tablet"))
        athanor = session.scalar(select(OracleCard).where(OracleCard.slug == "the-athanor"))
        conjunction = session.scalar(select(OracleCard).where(OracleCard.slug == "the-conjunction"))
        assert emerald is not None and athanor is not None and conjunction is not None
        for card in (emerald, athanor, conjunction):
            assert {"card_essence", "light", "shadow", "guidance", "reflection_question", "core_themes", "secondary_themes", "editorial_classification"} <= set(card.interpretation_content)
            assert "oracle_verse" not in card.interpretation_content
            assert card.publication_status is PublicationStatus.DRAFT
        athanor_symbol = session.scalar(select(Symbol).where(Symbol.slug == "athanor"))
        assert athanor_symbol is not None
        assert "does not use the lexical term athanor" in athanor_symbol.historical_context
        pending = session.scalar(select(Source).where(Source.citation_key == f"{CULTURAL_BATCH_02B_VERSION}:rosarium-pending"))
        assert pending is not None and "not used as verified quotation evidence" in pending.notes
        links = session.scalars(select(SymbolSource)).all()
        assert all("claim scope:" in (link.association_notes or "") for link in links if link.source_id in {source.id for source in session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_02B_VERSION}:%"))).all()})
        assert all(source.evidence_review_status is ReviewStatus.UNREVIEWED and source.publication_status is PublicationStatus.DRAFT for source in session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_02B_VERSION}:%"))))
        assert all(symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED and symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED for symbol in session.scalars(select(Symbol).where(Symbol.tradition_id == athanor_symbol.tradition_id)).all() if symbol.slug != "solve-et-coagula")


def test_batch_is_idempotent_and_draft_cards_are_ineligible() -> None:
    with _session() as session:
        seed_cultural_batch_02b(session)
        first = {table.name: len(session.execute(select(table)).all()) for table in (Source.__table__, Symbol.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        seed_cultural_batch_02b(session)
        second = {table.name: len(session.execute(select(table)).all()) for table in (Source.__table__, Symbol.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        assert second == first
        cards = session.scalars(select(OracleCard).where(OracleCard.slug.like("the-%")).where(OracleCard.slug != "the-mountain")).all()
        assert all(card.publication_status is PublicationStatus.DRAFT for card in cards)
        batch_source_ids = {source.id for source in session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_02B_VERSION}:%"))).all()}
        assert all(link.relationship_type in (SourceRelationshipType.HISTORICAL_EVIDENCE, SourceRelationshipType.TRANSLATION_EVIDENCE, SourceRelationshipType.CONTEXTUAL_REFERENCE) for link in session.scalars(select(SymbolSource)).all() if link.source_id in batch_source_ids)


def test_reimport_does_not_overwrite_reviewed_card() -> None:
    with _session() as session:
        seed_cultural_batch_02b(session)
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-emerald-tablet"))
        assert card is not None
        card.publication_status = PublicationStatus.PUBLISHED
        card.interpretation_content = {"card_essence": "reviewed content", "light": "x", "shadow": "x", "guidance": "x", "reflection_question": "x", "core_themes": ["x"], "secondary_themes": ["x"], "editorial_classification": {"status": "reviewed"}}
        session.flush()
        seed_cultural_batch_02b(session)
        assert card.publication_status is PublicationStatus.PUBLISHED
        assert card.interpretation_content["card_essence"] == "reviewed content"


def test_reimport_does_not_overwrite_reviewed_symbol_or_source() -> None:
    with _session() as session:
        seed_cultural_batch_02b(session)
        symbol = session.scalar(select(Symbol).where(Symbol.slug == "poimandres"))
        source = session.scalar(select(Source).where(Source.citation_key == f"{CULTURAL_BATCH_02B_VERSION}:harvard-ch-i"))
        assert symbol is not None and source is not None
        symbol.publication_status = PublicationStatus.PUBLISHED
        symbol.historical_evidence_review_status = ReviewStatus.REVIEWED
        symbol.modern_interpretation_review_status = ReviewStatus.REVIEWED
        symbol.historical_context = "reviewed symbol context"
        source.publication_status = PublicationStatus.PUBLISHED
        source.evidence_review_status = ReviewStatus.REVIEWED
        source.claim_supported = "reviewed source claim"
        session.flush()
        seed_cultural_batch_02b(session)
        assert symbol.historical_context == "reviewed symbol context"
        assert source.claim_supported == "reviewed source claim"
