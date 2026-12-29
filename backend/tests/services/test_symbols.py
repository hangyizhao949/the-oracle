from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.enums import HistoricalNameType, PublicationStatus, RelationshipType, ReviewStatus, SourceType
from app.models.relationship import SymbolRelationship
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.models.tradition import Tradition
from app.services.symbols import get_symbol, list_symbols


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _symbol(tradition: Tradition, slug: str, status: PublicationStatus) -> Symbol:
    return Symbol(
        tradition_id=tradition.id, slug=slug, canonical_name=slug.title(), category="rune",
        historical_context="historical", primary_source_meaning="meaning", misuse_constraints="safety",
        historical_name_status=HistoricalNameType.HISTORICALLY_ATTESTED,
        historical_evidence_review_status=ReviewStatus.REVIEWED,
        modern_interpretation_review_status=ReviewStatus.REVIEWED,
        publication_status=status,
    )


def test_list_symbols_is_published_by_default_and_returns_total_metadata() -> None:
    with _session() as session:
        tradition = Tradition(code="futhark", name="Futhark")
        session.add(tradition)
        session.flush()
        session.add_all([_symbol(tradition, "raidho", PublicationStatus.PUBLISHED), _symbol(tradition, "ansuz", PublicationStatus.DRAFT)])
        session.commit()

        page = list_symbols(session, page=1, page_size=1)
        assert page.total == 1
        assert page.total_pages == 1
        assert [item.slug for item in page.items] == ["raidho"]


def test_symbol_detail_separates_claims_and_exposes_only_supported_sources() -> None:
    with _session() as session:
        tradition = Tradition(code="futhark", name="Futhark")
        source = Source(citation_key="primary", source_type=SourceType.PRIMARY, title="Primary", claim_supported="attests meaning", publication_status=PublicationStatus.PUBLISHED, evidence_review_status=ReviewStatus.REVIEWED)
        hidden_source = Source(citation_key="draft", source_type=SourceType.PRIMARY, title="Draft", claim_supported="unreviewed", publication_status=PublicationStatus.DRAFT)
        source_symbol = _symbol(tradition, "raidho", PublicationStatus.PUBLISHED)
        target = _symbol(tradition, "ansuz", PublicationStatus.PUBLISHED)
        session.add_all([tradition, source, hidden_source])
        session.flush()
        source_symbol.tradition_id = tradition.id
        target.tradition_id = tradition.id
        session.add_all([source_symbol, target])
        session.flush()
        session.add_all([
            SymbolSource(symbol_id=source_symbol.id, source_id=source.id, relationship_type="historical_evidence"),
            SymbolSource(symbol_id=source_symbol.id, source_id=hidden_source.id, relationship_type="historical_evidence"),
            SymbolRelationship(source_symbol_id=source_symbol.id, target_symbol_id=target.id, relationship_type=RelationshipType.HISTORICAL_CONNECTION, description="evidence-backed", evidence_source_id=source.id),
        ])
        session.commit()

        detail = get_symbol(session, "raidho")
        assert detail is not None
        assert detail.historical_evidence.primary_source_meaning == "meaning"
        assert detail.modern_interpretation.review_status == "reviewed"
        assert detail.cultural_safety.misuse_constraints == "safety"
        assert [item.citation_key for item in detail.sources] == ["primary"]
        assert detail.relationships[0].classification == "historical"
        assert detail.relationships[0].evidence_source is not None


def test_symbol_detail_omits_historical_relationship_with_draft_evidence() -> None:
    with _session() as session:
        tradition = Tradition(code="futhark", name="Futhark")
        source = Source(citation_key="draft", source_type=SourceType.PRIMARY, title="Draft", claim_supported="pending", publication_status=PublicationStatus.DRAFT)
        source_symbol = _symbol(tradition, "raidho", PublicationStatus.PUBLISHED)
        target = _symbol(tradition, "ansuz", PublicationStatus.PUBLISHED)
        session.add_all([tradition, source])
        session.flush()
        source_symbol.tradition_id = tradition.id
        target.tradition_id = tradition.id
        session.add_all([source_symbol, target])
        session.flush()
        session.add(SymbolRelationship(source_symbol_id=source_symbol.id, target_symbol_id=target.id, relationship_type=RelationshipType.HISTORICAL_CONNECTION, description="not public", evidence_source_id=source.id))
        session.commit()

        detail = get_symbol(session, "raidho")
        assert detail is not None
        assert detail.relationships == []
