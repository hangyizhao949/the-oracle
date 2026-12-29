from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import PublicationStatus, ReviewStatus, SourceRelationshipType
from app.seed.cultural_knowledge_001 import (
    CULTURAL_KNOWLEDGE_VERSION,
    HISTORICAL_QUOTATIONS,
    CULTURAL_REVIEW_VERSION,
    seed_cultural_knowledge_001,
)


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def test_cultural_knowledge_001_reuses_existing_gen_and_mountain_records() -> None:
    with _session() as session:
        seed_cultural_knowledge_001(session)
        session.commit()

        tradition = session.scalar(select(Tradition).where(Tradition.code == "iching"))
        symbol = session.scalar(select(Symbol).where(Symbol.slug == "gen"))
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))

        assert tradition is not None and symbol is not None and card is not None
        assert symbol.tradition_id == tradition.id
        assert card.card_symbols[0].symbol_id == symbol.id
        assert card.interpretation_content["core_themes"] == ["Stillness", "Timing", "Boundaries"]
        assert card.interpretation_content["card_essence"].startswith("Not every moment asks you")
        assert card.interpretation_content["reflection_question"] == "What in my life calls for stillness, and what is ready for movement?"
        assert symbol.modern_interpretation == card.interpretation_content["card_essence"]
        assert card.publication_status is PublicationStatus.DRAFT
        assert symbol.publication_status is PublicationStatus.DRAFT
        assert symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED
        assert symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED


def test_cultural_knowledge_001_records_unverified_quotes_and_no_vague_commentary_sources() -> None:
    with _session() as session:
        seed_cultural_knowledge_001(session)
        session.commit()

        sources = session.scalars(select(Source)).all()
        quotation_sources = [source for source in sources if source.citation_key.startswith(CULTURAL_KNOWLEDGE_VERSION)]
        assert len(quotation_sources) == len(HISTORICAL_QUOTATIONS)
        assert all(source.evidence_review_status is ReviewStatus.UNREVIEWED for source in quotation_sources)
        assert all(source.publication_status is PublicationStatus.DRAFT for source in quotation_sources)
        assert all("formal source evidence review remains unreviewed" in source.notes.lower() for source in quotation_sources)
        assert all(source.source_url for source in quotation_sources)
        assert all(CULTURAL_REVIEW_VERSION in source.notes for source in quotation_sources)
        assert not any("Zhengyi" in source.title or "Yi Cheng Zhuan" in source.title for source in sources)

        associations = session.scalars(select(SymbolSource)).all()
        assert all(
            association.relationship_type is not SourceRelationshipType.MODERN_INTERPRETATION
            for association in associations
            if association.source_id in {source.id for source in quotation_sources}
        )


def test_cultural_knowledge_001_is_idempotent_and_does_not_store_oracle_verses() -> None:
    with _session() as session:
        seed_cultural_knowledge_001(session)
        first_counts = {
            table.name: len(session.execute(select(table)).all())
            for table in (Source.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)
        }

        seed_cultural_knowledge_001(session)
        second_counts = {
            table.name: len(session.execute(select(table)).all())
            for table in (Source.__table__, SymbolSource.__table__, OracleCard.__table__, CardSymbol.__table__)
        }

        assert second_counts == first_counts
        assert "oracle_verse" not in OracleCard.__table__.columns


def test_cultural_review_keeps_historical_and_editorial_claims_separate() -> None:
    with _session() as session:
        seed_cultural_knowledge_001(session)
        session.commit()

        symbol = session.scalar(select(Symbol).where(Symbol.slug == "gen"))
        card = session.scalar(select(OracleCard).where(OracleCard.slug == "the-mountain"))
        assert symbol is not None and card is not None
        assert symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED
        assert symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED
        assert card.publication_status is PublicationStatus.DRAFT
        assert "original modern editorial" in card.interpretation_content["editorial_classification"]["light"].lower()
