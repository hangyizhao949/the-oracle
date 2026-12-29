from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import CardRole, PublicationStatus, ReviewStatus, SourceRelationshipType
from app.seed.cultural_batch_01a import CULTURAL_BATCH_01A_VERSION, seed_cultural_batch_01a


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def test_batch_imports_all_cards_and_preserves_mountain() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        cards = session.scalars(select(OracleCard).order_by(OracleCard.slug)).all()
        names = {card.name for card in cards}
        assert {"The Mountain", "The Beginning", "The Waiting", "The Harmony", "The Divide", "The Awakening", "The Deep Water", "The Influence", "The Ascent", "The Turning", "The Gradual Path", "The Unfinished"} == names
        mountain = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
        assert mountain is not None
        assert mountain.name == "The Mountain"
        assert mountain.card_symbols[0].role is CardRole.PRIMARY
        assert len(cards) == 12


def test_batch_import_is_idempotent_and_links_three_sources_per_new_symbol() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        first = {table.name: len(session.execute(select(table)).all()) for table in (Tradition.__table__, Symbol.__table__, Source.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        seed_cultural_batch_01a(session)
        second = {table.name: len(session.execute(select(table)).all()) for table in (Tradition.__table__, Symbol.__table__, Source.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)}
        assert second == first
        batch_sources = session.scalars(select(Source).where(Source.citation_key.like(f"{CULTURAL_BATCH_01A_VERSION}:%"))).all()
        assert len(batch_sources) == 33
        assert all("not an independent historical work" in source.notes for source in batch_sources)
        assert all(source.publication_status is PublicationStatus.DRAFT and source.evidence_review_status is ReviewStatus.UNREVIEWED for source in batch_sources)


def test_batch_separates_historical_sources_from_modern_editorial_content() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "pi"))
        symbol = session.scalar(select(Symbol).where(Symbol.slug == "pi"))
        assert card is not None and symbol is not None
        assert card.interpretation_content["card_essence"].startswith("When connection breaks down")
        assert "modern editorial" in card.interpretation_content["editorial_classification"]["modern_editorial"]
        assert symbol.modern_interpretation == card.interpretation_content["card_essence"]
        assert all(link.relationship_type is SourceRelationshipType.HISTORICAL_EVIDENCE for link in symbol.symbol_sources)
        assert all("Exact quotation:" in link.source.notes for link in symbol.symbol_sources)
        assert symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED
        assert symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED


def test_batch_preserves_revised_divide_and_gradual_path_content() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        divide = session.scalar(select(OracleCard).where(OracleCard.slug == "pi"))
        gradual = session.scalar(select(OracleCard).where(OracleCard.slug == "jian"))
        assert divide is not None and gradual is not None
        assert divide.name == "The Divide"
        assert divide.interpretation_content["core_themes"] == ["Separation", "Blocked Exchange", "Conservation"]
        assert divide.interpretation_content["card_essence"].startswith("When connection breaks down")
        assert gradual.name == "The Gradual Path"
        assert gradual.interpretation_content["core_themes"] == ["Gradual Development", "Proper Sequence", "Maturation"]
        assert gradual.interpretation_content["card_essence"].startswith("Some changes cannot be hurried")


def test_batch_cards_are_draft_and_have_no_permanent_oracle_verses() -> None:
    with _session() as session:
        seed_cultural_batch_01a(session)
        cards = session.scalars(select(OracleCard).where(OracleCard.slug != "the-mountain")).all()
        assert all(card.publication_status is PublicationStatus.DRAFT for card in cards)
        assert all("oracle_verse" not in (card.interpretation_content or {}) for card in cards)
        assert "oracle_verse" not in OracleCard.__table__.columns
