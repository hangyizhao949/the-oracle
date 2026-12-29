"""Public, evidence-aware symbol query services."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.enums import (
    HistoricalNameType,
    PublicationStatus,
    RelationshipType,
    ReviewStatus,
    SourceRelationshipType,
    SourceType,
)
from app.models.symbol import Symbol
from app.models.source import Source
from app.models.symbol_source import SymbolSource
from app.models.relationship import SymbolRelationship
from app.schemas.common import Page, PageParams, RelationshipResponse, SourceResponse
from app.schemas.symbol import (
    CulturalSafety,
    HistoricalEvidence,
    ModernInterpretation,
    SymbolDetail,
    SymbolSummary,
)
from app.services._query import paginate


def _summary(row: Symbol) -> SymbolSummary:
    return SymbolSummary.model_validate(row)


def list_symbols(
    session: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    tradition: UUID | str | None = None,
    category: str | None = None,
    historical_name_status: HistoricalNameType | str | None = None,
    publication_status: PublicationStatus | str | None = None,
    review: ReviewStatus | str | None = None,
) -> Page[SymbolSummary]:
    statement = select(Symbol).options(joinedload(Symbol.tradition)).order_by(Symbol.canonical_name)
    status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    statement = statement.where(Symbol.publication_status == status)
    if tradition is not None:
        try:
            tradition_id = UUID(str(tradition))
            statement = statement.where(Symbol.tradition_id == tradition_id)
        except ValueError:
            statement = statement.where(Symbol.tradition.has(code=str(tradition)))
    if category is not None:
        statement = statement.where(Symbol.category == category)
    if historical_name_status is not None:
        statement = statement.where(Symbol.historical_name_status == HistoricalNameType(historical_name_status))
    if review is not None:
        review_value = ReviewStatus(review)
        statement = statement.where(or_(
            Symbol.historical_evidence_review_status == review_value,
            Symbol.modern_interpretation_review_status == review_value,
        ))
    return paginate(session, statement, PageParams(page=page, page_size=page_size), _summary)


def _source_response(source: object) -> SourceResponse:
    return SourceResponse.model_validate(source)


def get_symbol(
    session: Session,
    identifier: UUID | str,
    *,
    publication_status: PublicationStatus | str | None = None,
) -> SymbolDetail | None:
    statement = select(Symbol).options(
        joinedload(Symbol.tradition),
        selectinload(Symbol.symbol_sources).joinedload(SymbolSource.source),
        selectinload(Symbol.outgoing_relationships).joinedload(SymbolRelationship.target_symbol).joinedload(Symbol.tradition),
        selectinload(Symbol.outgoing_relationships).joinedload(SymbolRelationship.evidence_source),
        selectinload(Symbol.incoming_relationships).joinedload(SymbolRelationship.source_symbol).joinedload(Symbol.tradition),
        selectinload(Symbol.incoming_relationships).joinedload(SymbolRelationship.evidence_source),
    )
    try:
        statement = statement.where(Symbol.id == UUID(str(identifier)))
    except ValueError:
        statement = statement.where(Symbol.slug == str(identifier))
    status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    symbol = session.scalar(statement.where(Symbol.publication_status == status))
    if symbol is None:
        return None
    sources = [
        association.source for association in symbol.symbol_sources
        if association.source is not None and association.source.publication_status == status
    ]
    relationships: list[RelationshipResponse] = []
    all_relationships = list(symbol.outgoing_relationships)
    for relation in symbol.incoming_relationships:
        # Present an incoming edge from this symbol's perspective.
        all_relationships.append(relation)
    for relation in all_relationships:
        relation_type = RelationshipType(relation.relationship_type)
        target = relation.target_symbol if relation.source_symbol_id == symbol.id else relation.source_symbol
        if target.publication_status != status:
            continue
        evidence = relation.evidence_source
        if relation_type is RelationshipType.HISTORICAL_CONNECTION:
            # A historical edge is only public when its evidence is public at
            # the same lifecycle boundary as the requested symbol view.
            if (
                evidence is None
                or evidence.publication_status != status
                or SourceType(evidence.source_type)
                not in {SourceType.PRIMARY, SourceType.TRANSLATION, SourceType.SCHOLARLY}
            ):
                continue
            classification = "historical"
        elif relation_type in {RelationshipType.THEMATIC_COMPLEMENT, RelationshipType.THEMATIC_CONTRAST, RelationshipType.SHARED_DIMENSION}:
            classification = "editorial"
            evidence = None
        else:
            classification = "editorial"
        relationships.append(RelationshipResponse(
            id=relation.id,
            relationship_type=relation_type.value,
            classification=classification,
            description=relation.description,
            target_symbol_id=target.id,
            target_symbol_slug=target.slug,
            target_symbol_name=target.canonical_name,
            evidence_source=_source_response(evidence) if evidence is not None and evidence.publication_status == status else None,
        ))
    return SymbolDetail(
        id=symbol.id,
        slug=symbol.slug,
        canonical_name=symbol.canonical_name,
        category=symbol.category,
        tradition=symbol.tradition,
        historical_evidence=HistoricalEvidence(
            historical_context=symbol.historical_context,
            original_name=symbol.original_name,
            original_language_code=symbol.original_language_code,
            translated_name=symbol.translated_name,
            translation_language_code=symbol.translation_language_code,
            translation_notes=symbol.translation_notes,
            primary_source_meaning=symbol.primary_source_meaning,
            historical_name_status=symbol.historical_name_status,
            review_status=symbol.historical_evidence_review_status,
        ),
        modern_interpretation=ModernInterpretation(
            modern_name=symbol.modern_name,
            modern_interpretation=symbol.modern_interpretation,
            modern_usage_notes=symbol.modern_usage_notes,
            relevant_themes=symbol.relevant_themes,
            visual_motifs=symbol.visual_motifs,
            confidence=symbol.confidence,
            review_status=symbol.modern_interpretation_review_status,
        ),
        cultural_safety=CulturalSafety(misuse_constraints=symbol.misuse_constraints),
        sources=[_source_response(source) for source in sources],
        relationships=relationships,
    )
