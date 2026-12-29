"""Internal, transaction-scoped review and publication workflow."""

from __future__ import annotations

from uuid import UUID

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import PublicationStatus, ReviewStatus, SourceRelationshipType
from app.models.oracle_card import CardSymbol, OracleCard
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource
from app.schemas.card_content import OracleCardInterpretationContent


class ReviewWorkflowError(ValueError):
    """A review or publication precondition was not satisfied."""


_DIRECT_EVIDENCE_TYPES = frozenset(
    {SourceRelationshipType.HISTORICAL_EVIDENCE, SourceRelationshipType.TRANSLATION_EVIDENCE}
)


def _source(session: Session, source_id: UUID) -> Source:
    source = session.get(Source, source_id)
    if source is None:
        raise ReviewWorkflowError("source not found")
    return source


def _symbol(session: Session, symbol_id: UUID) -> Symbol:
    symbol = session.scalar(
        select(Symbol)
        .options(selectinload(Symbol.symbol_sources).joinedload(SymbolSource.source))
        .where(Symbol.id == symbol_id)
    )
    if symbol is None:
        raise ReviewWorkflowError("symbol not found")
    return symbol


def _card(session: Session, card_id: UUID) -> OracleCard:
    card = session.scalar(
        select(OracleCard)
        .options(
            selectinload(OracleCard.card_symbols)
            .joinedload(CardSymbol.symbol)
            .selectinload(Symbol.symbol_sources)
            .joinedload(SymbolSource.source)
        )
        .where(OracleCard.id == card_id)
    )
    if card is None:
        raise ReviewWorkflowError("oracle card not found")
    return card


def _direct_sources(symbol: Symbol) -> list[Source]:
    return [
        link.source
        for link in symbol.symbol_sources
        if link.relationship_type in _DIRECT_EVIDENCE_TYPES and link.source is not None
    ]


def has_reviewed_historical_evidence(symbol: Symbol) -> bool:
    """Return whether a symbol has reviewed, published direct evidence."""
    sources = _direct_sources(symbol)
    return (
        symbol.historical_evidence_review_status is ReviewStatus.REVIEWED
        and bool(sources)
        and all(
            source.evidence_review_status is ReviewStatus.REVIEWED
            and source.publication_status is PublicationStatus.PUBLISHED
            for source in sources
        )
    )


def is_valid_interpretation_content(card: OracleCard) -> bool:
    if card.interpretation_content is None:
        return False
    try:
        OracleCardInterpretationContent.model_validate(card.interpretation_content)
    except ValidationError:
        return False
    return True


def review_source_evidence(session: Session, source_id: UUID) -> Source:
    source = _source(session, source_id)
    if source.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("published or archived source cannot be edited")
    if source.evidence_review_status is ReviewStatus.REJECTED:
        raise ReviewWorkflowError("rejected source evidence requires explicit correction before review")
    source.evidence_review_status = ReviewStatus.REVIEWED
    session.flush()
    return source


def publish_source(session: Session, source_id: UUID) -> Source:
    source = _source(session, source_id)
    if source.evidence_review_status is not ReviewStatus.REVIEWED:
        raise ReviewWorkflowError("source evidence must be reviewed before publication")
    if source.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("only draft sources can be published")
    source.publication_status = PublicationStatus.PUBLISHED
    session.flush()
    return source


def review_symbol_historical_evidence(session: Session, symbol_id: UUID) -> Symbol:
    symbol = _symbol(session, symbol_id)
    if symbol.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("published or archived symbol cannot be edited")
    sources = _direct_sources(symbol)
    if not sources:
        raise ReviewWorkflowError("historical review requires a direct evidence source")
    if any(source.evidence_review_status is ReviewStatus.REJECTED for source in sources):
        raise ReviewWorkflowError("rejected evidence cannot support historical review")
    if any(source.evidence_review_status is not ReviewStatus.REVIEWED for source in sources):
        raise ReviewWorkflowError("all direct evidence sources must be reviewed")
    symbol.historical_evidence_review_status = ReviewStatus.REVIEWED
    session.flush()
    return symbol


def review_symbol_modern_interpretation(session: Session, symbol_id: UUID) -> Symbol:
    symbol = _symbol(session, symbol_id)
    if symbol.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("published or archived symbol cannot be edited")
    if symbol.modern_interpretation_review_status is ReviewStatus.REJECTED:
        raise ReviewWorkflowError("rejected modern interpretation requires explicit correction before review")
    symbol.modern_interpretation_review_status = ReviewStatus.REVIEWED
    session.flush()
    return symbol


def publish_symbol(session: Session, symbol_id: UUID) -> Symbol:
    symbol = _symbol(session, symbol_id)
    if symbol.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("only draft symbols can be published")
    if symbol.historical_evidence_review_status is not ReviewStatus.REVIEWED:
        raise ReviewWorkflowError("historical evidence must be reviewed before symbol publication")
    if symbol.modern_interpretation_review_status is not ReviewStatus.REVIEWED:
        raise ReviewWorkflowError("modern interpretation must be reviewed before symbol publication")
    if not has_reviewed_historical_evidence(symbol):
        raise ReviewWorkflowError("direct evidence sources must be reviewed and published")
    symbol.publication_status = PublicationStatus.PUBLISHED
    session.flush()
    return symbol


def _primary_symbol(card: OracleCard) -> Symbol:
    primary = [association.symbol for association in card.card_symbols if association.role.value == "primary"]
    if len(primary) != 1:
        raise ReviewWorkflowError("card publication requires exactly one primary symbol")
    return primary[0]


def publish_card(session: Session, card_id: UUID) -> OracleCard:
    card = _card(session, card_id)
    if card.publication_status is not PublicationStatus.DRAFT:
        raise ReviewWorkflowError("only draft cards can be published")
    if not is_valid_interpretation_content(card):
        raise ReviewWorkflowError("card interpretation content is missing or invalid")
    symbol = _primary_symbol(card)
    if symbol.publication_status is not PublicationStatus.PUBLISHED:
        raise ReviewWorkflowError("primary symbol must be explicitly published first")
    if symbol.historical_evidence_review_status is not ReviewStatus.REVIEWED:
        raise ReviewWorkflowError("historical evidence must be reviewed before card publication")
    if symbol.modern_interpretation_review_status is not ReviewStatus.REVIEWED:
        raise ReviewWorkflowError("modern interpretation must be reviewed before card publication")
    if not has_reviewed_historical_evidence(symbol):
        raise ReviewWorkflowError("card requires reviewed and published direct evidence")
    card.publication_status = PublicationStatus.PUBLISHED
    session.flush()
    return card


def withdraw_card(session: Session, card_id: UUID) -> OracleCard:
    card = _card(session, card_id)
    if card.publication_status is not PublicationStatus.PUBLISHED:
        raise ReviewWorkflowError("only published cards can be withdrawn")
    card.publication_status = PublicationStatus.ARCHIVED
    session.flush()
    return card


def inspect_card_for_review(session: Session, card_id: UUID) -> dict[str, object]:
    """Return internal reviewer data without adding a public mutation surface."""
    card = _card(session, card_id)
    symbols: list[dict[str, object]] = []
    for association in sorted(card.card_symbols, key=lambda item: item.display_order):
        symbol = association.symbol
        symbols.append(
            {
                "role": association.role.value,
                "symbol": symbol,
                "historical_evidence_review_status": symbol.historical_evidence_review_status.value,
                "modern_interpretation_review_status": symbol.modern_interpretation_review_status.value,
                "sources": [
                    {
                        "source": link.source,
                        "relationship_type": link.relationship_type.value,
                        "association_notes": link.association_notes,
                    }
                    for link in symbol.symbol_sources
                    if link.source is not None
                ],
            }
        )
    return {"card": card, "interpretation_content": card.interpretation_content, "symbols": symbols}


__all__ = [
    "ReviewWorkflowError",
    "has_reviewed_historical_evidence",
    "inspect_card_for_review",
    "is_valid_interpretation_content",
    "publish_card",
    "publish_source",
    "publish_symbol",
    "review_source_evidence",
    "review_symbol_historical_evidence",
    "review_symbol_modern_interpretation",
    "withdraw_card",
]
