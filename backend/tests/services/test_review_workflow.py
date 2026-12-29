from __future__ import annotations

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import CardSymbol, OracleCard, Source, Symbol, SymbolSource, Tradition
from app.models.enums import CardRole, HistoricalNameType, PublicationStatus, ReviewStatus, SourceRelationshipType, SourceType
from app.services.reading_engine import ReadingEngine
from app.services.review_workflow import (
    ReviewWorkflowError,
    inspect_card_for_review,
    publish_card,
    publish_source,
    publish_symbol,
    review_source_evidence,
    review_symbol_historical_evidence,
    review_symbol_modern_interpretation,
    withdraw_card,
)


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _content() -> dict:
    return {
        "card_essence": "A grounded editorial essence.",
        "light": "Clarity and care.",
        "shadow": "Avoidance and excess.",
        "guidance": "Take the next responsible step.",
        "reflection_question": "What deserves attention now?",
        "core_themes": ["Clarity"],
        "secondary_themes": ["Care"],
        "editorial_classification": {"modern_editorial": "Original editorial content."},
    }


def _fixture(session: Session, *, contextual_only: bool = False, valid_content: bool = True) -> tuple[OracleCard, Symbol, Source, Source]:
    tradition = Tradition(code="review-tradition", name="Review Tradition")
    session.add(tradition)
    session.flush()
    symbol = Symbol(
        tradition_id=tradition.id,
        slug="review-symbol",
        canonical_name="Review Symbol",
        category="fixture",
        historical_context="Attested context.",
        primary_source_meaning="Scoped meaning.",
        misuse_constraints="Do not generalize.",
        historical_name_status=HistoricalNameType.UNCERTAIN,
        modern_interpretation="Modern editorial interpretation.",
        historical_evidence_review_status=ReviewStatus.UNREVIEWED,
        modern_interpretation_review_status=ReviewStatus.UNREVIEWED,
        publication_status=PublicationStatus.DRAFT,
    )
    direct = Source(
        citation_key="review-direct",
        source_type=SourceType.PRIMARY,
        title="Direct source",
        claim_supported="Directly relevant claim.",
        evidence_review_status=ReviewStatus.UNREVIEWED,
        publication_status=PublicationStatus.DRAFT,
    )
    contextual = Source(
        citation_key="review-contextual",
        source_type=SourceType.REFERENCE,
        title="Contextual source",
        claim_supported="Context only.",
        evidence_review_status=ReviewStatus.UNREVIEWED,
        publication_status=PublicationStatus.DRAFT,
    )
    card = OracleCard(
        slug="review-card",
        name="Review Card",
        interpretation_content=_content() if valid_content else None,
        publication_status=PublicationStatus.DRAFT,
    )
    session.add_all([symbol, direct, contextual, card])
    session.flush()
    session.add(CardSymbol(card_id=card.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
    session.add(SymbolSource(symbol_id=symbol.id, source_id=direct.id, relationship_type=SourceRelationshipType.CONTEXTUAL_REFERENCE if contextual_only else SourceRelationshipType.HISTORICAL_EVIDENCE, association_notes="Claim scope: fixture."))
    if not contextual_only:
        session.add(SymbolSource(symbol_id=symbol.id, source_id=contextual.id, relationship_type=SourceRelationshipType.CONTEXTUAL_REFERENCE, association_notes="Claim scope: context only."))
    session.commit()
    return card, symbol, direct, contextual


def test_review_tracks_are_independent_and_contextual_only_evidence_is_rejected() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session, contextual_only=True)
        review_source_evidence(session, direct.id)
        try:
            review_symbol_historical_evidence(session, symbol.id)
        except ReviewWorkflowError:
            pass
        else:
            raise AssertionError("contextual-only evidence must not pass historical review")
        assert symbol.historical_evidence_review_status is ReviewStatus.UNREVIEWED
        assert symbol.modern_interpretation_review_status is ReviewStatus.UNREVIEWED
        assert direct.publication_status is PublicationStatus.DRAFT
        assert card.publication_status is PublicationStatus.DRAFT


def test_publish_card_requires_reviewed_and_published_dependencies() -> None:
    with _session() as session:
        card, symbol, direct, contextual = _fixture(session)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        try:
            publish_card(session, card.id)
        except ReviewWorkflowError:
            pass
        else:
            raise AssertionError("draft dependency must block publication")
        assert card.publication_status is PublicationStatus.DRAFT
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        publish_card(session, card.id)
        assert card.publication_status is PublicationStatus.PUBLISHED
        assert symbol.publication_status is PublicationStatus.PUBLISHED
        assert direct.publication_status is PublicationStatus.PUBLISHED
        assert contextual.publication_status is PublicationStatus.DRAFT


def test_publish_rejects_pending_modern_review_invalid_content_and_rejected_source() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        publish_source(session, direct.id)
        try:
            publish_symbol(session, symbol.id)
        except ReviewWorkflowError:
            pass
        else:
            raise AssertionError("pending modern review must block symbol publication")
        assert symbol.publication_status is PublicationStatus.DRAFT

    with _session() as session:
        card, symbol, direct, _ = _fixture(session, valid_content=False)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        try:
            publish_card(session, card.id)
        except ReviewWorkflowError:
            pass
        else:
            raise AssertionError("invalid interpretation content must block publication")
        assert card.publication_status is PublicationStatus.DRAFT

    with _session() as session:
        _, symbol, direct, _ = _fixture(session)
        direct.evidence_review_status = ReviewStatus.REJECTED
        session.flush()
        try:
            review_symbol_historical_evidence(session, symbol.id)
        except ReviewWorkflowError:
            pass
        else:
            raise AssertionError("rejected evidence must block historical review")


def test_inspection_includes_editorial_content_and_claim_scoped_source_metadata() -> None:
    with _session() as session:
        card, _, _, _ = _fixture(session)
        inspection = inspect_card_for_review(session, card.id)
        assert inspection["interpretation_content"]["card_essence"] == "A grounded editorial essence."
        source_entry = next(
            entry for entry in inspection["symbols"][0]["sources"]
            if entry["relationship_type"] == "historical_evidence"
        )
        assert source_entry["relationship_type"] == "historical_evidence"
        assert "Claim scope" in source_entry["association_notes"]


def test_shared_dependencies_are_not_promoted_by_card_publication() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session)
        second = OracleCard(slug="review-card-two", name="Review Card Two", interpretation_content=_content(), publication_status=PublicationStatus.DRAFT)
        session.add(second)
        session.flush()
        session.add(CardSymbol(card_id=second.id, symbol_id=symbol.id, role=CardRole.PRIMARY, display_order=0))
        session.commit()
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        publish_card(session, card.id)
        assert card.publication_status is PublicationStatus.PUBLISHED
        assert second.publication_status is PublicationStatus.DRAFT


def test_withdrawal_archives_card_without_archiving_shared_symbol() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        publish_card(session, card.id)
        withdraw_card(session, card.id)
        assert card.publication_status is PublicationStatus.ARCHIVED
        assert symbol.publication_status is PublicationStatus.PUBLISHED
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []


def test_review_operations_cannot_mutate_published_dependencies() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        publish_card(session, card.id)
        for operation, identifier in (
            (review_source_evidence, direct.id),
            (review_symbol_historical_evidence, symbol.id),
            (review_symbol_modern_interpretation, symbol.id),
        ):
            try:
                operation(session, identifier)
            except ReviewWorkflowError:
                pass
            else:
                raise AssertionError("published dependencies must not be edited")


def test_reading_eligibility_requires_historical_sources_and_valid_content() -> None:
    with _session() as session:
        card, symbol, direct, _ = _fixture(session)
        review_source_evidence(session, direct.id)
        review_symbol_historical_evidence(session, symbol.id)
        review_symbol_modern_interpretation(session, symbol.id)
        publish_source(session, direct.id)
        publish_symbol(session, symbol.id)
        publish_card(session, card.id)
        assert len(ReadingEngine._eligible_cards(session, symbol.tradition_id)) == 1
        symbol.historical_evidence_review_status = ReviewStatus.UNREVIEWED
        session.flush()
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []
        symbol.historical_evidence_review_status = ReviewStatus.REVIEWED
        direct.evidence_review_status = ReviewStatus.UNREVIEWED
        session.flush()
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []
        direct.evidence_review_status = ReviewStatus.REVIEWED
        direct.publication_status = PublicationStatus.DRAFT
        session.flush()
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []
        direct.publication_status = PublicationStatus.PUBLISHED
        symbol.publication_status = PublicationStatus.DRAFT
        session.flush()
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []
        symbol.publication_status = PublicationStatus.PUBLISHED
        card.interpretation_content = None
        session.flush()
        assert ReadingEngine._eligible_cards(session, symbol.tradition_id) == []
