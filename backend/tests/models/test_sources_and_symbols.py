"""Contract tests for source and symbol models."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import CheckConstraint, UniqueConstraint, inspect
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.models.enums import HistoricalNameType, PublicationStatus, ReviewStatus, SourceType
from app.models.source import Source
from app.models.symbol import Symbol


def _column(model: type, name: str):
    return inspect(model).columns[name]


def test_source_core_fields_are_required_and_citation_key_is_unique() -> None:
    assert isinstance(_column(Source, "id").type, UUID)
    assert not _column(Source, "citation_key").nullable
    assert not _column(Source, "source_type").nullable
    assert not _column(Source, "title").nullable
    assert not _column(Source, "claim_supported").nullable
    assert any(
        constraint.name == "uq_sources_citation_key"
        for constraint in Source.__table__.constraints
    )


def test_source_language_and_editorial_fields_are_optional() -> None:
    for field in (
        "author",
        "language_code",
        "original_title",
        "translator_or_editor",
    ):
        assert _column(Source, field).nullable


def test_source_uses_explicit_evidence_review_and_publication_states() -> None:
    assert _column(Source, "evidence_review_status").type.enum_class is ReviewStatus
    assert _column(Source, "publication_status").type.enum_class is PublicationStatus
    source = Source(
        citation_key="corpus-hermeticum",
        source_type=SourceType.PRIMARY,
        title="Corpus Hermeticum",
        claim_supported="The corpus contains the cited passage.",
        evidence_review_status=ReviewStatus.REVIEWED,
        publication_status=PublicationStatus.DRAFT,
    )
    assert source.evidence_review_status is ReviewStatus.REVIEWED
    assert source.publication_status is PublicationStatus.DRAFT


def test_source_enum_columns_persist_lowercase_enum_values() -> None:
    assert _column(Source, "source_type").type.enums == [
        status.value for status in SourceType
    ]
    assert _column(Source, "evidence_review_status").type.enums == [
        status.value for status in ReviewStatus
    ]
    assert _column(Source, "publication_status").type.enums == [
        status.value for status in PublicationStatus
    ]


def test_symbol_requires_tradition_and_core_historical_fields() -> None:
    for field in (
        "tradition_id",
        "canonical_name",
        "category",
        "historical_context",
        "primary_source_meaning",
        "misuse_constraints",
    ):
        assert not _column(Symbol, field).nullable
    assert isinstance(_column(Symbol, "tradition_id").type, UUID)
    assert next(iter(_column(Symbol, "tradition_id").foreign_keys)).target_fullname == "traditions.id"


def test_symbol_slug_is_unique_within_its_tradition() -> None:
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_symbols_tradition_slug"
        and {column.name for column in constraint.columns} == {"tradition_id", "slug"}
        for constraint in Symbol.__table__.constraints
    )


def test_symbol_preserves_independent_historical_and_modern_review_states() -> None:
    assert _column(Symbol, "historical_name_status").type.enum_class is HistoricalNameType
    assert _column(Symbol, "historical_evidence_review_status").type.enum_class is ReviewStatus
    assert _column(Symbol, "modern_interpretation_review_status").type.enum_class is ReviewStatus
    assert _column(Symbol, "publication_status").type.enum_class is PublicationStatus

    symbol = Symbol(
        tradition_id="cc97a508-244b-4ca5-896a-3011a5979a79",
        slug="ouroboros",
        canonical_name="Ouroboros",
        category="cosmological symbol",
        historical_context="Appears in Greco-Egyptian alchemical sources.",
        primary_source_meaning="Cycles of renewal and enclosure.",
        misuse_constraints="Do not present as universal or ahistorical.",
        historical_name_status=HistoricalNameType.HISTORICALLY_ATTESTED,
        historical_evidence_review_status=ReviewStatus.REVIEWED,
        modern_interpretation_review_status=ReviewStatus.NEEDS_REVIEW,
        publication_status=PublicationStatus.DRAFT,
        confidence=Decimal("0.75"),
    )
    assert symbol.historical_evidence_review_status is ReviewStatus.REVIEWED
    assert symbol.modern_interpretation_review_status is ReviewStatus.NEEDS_REVIEW


def test_symbol_enum_columns_persist_lowercase_enum_values() -> None:
    assert _column(Symbol, "historical_name_status").type.enums == [
        status.value for status in HistoricalNameType
    ]
    assert _column(Symbol, "historical_evidence_review_status").type.enums == [
        status.value for status in ReviewStatus
    ]
    assert _column(Symbol, "modern_interpretation_review_status").type.enums == [
        status.value for status in ReviewStatus
    ]
    assert _column(Symbol, "publication_status").type.enums == [
        status.value for status in PublicationStatus
    ]


def test_symbol_uses_jsonb_taxonomy_fields_and_bounded_confidence() -> None:
    assert isinstance(_column(Symbol, "relevant_themes").type, JSONB)
    assert isinstance(_column(Symbol, "visual_motifs").type, JSONB)
    assert any(
        isinstance(constraint, CheckConstraint)
        and "confidence >= 0" in str(constraint.sqltext)
        and "confidence <= 1" in str(constraint.sqltext)
        for constraint in Symbol.__table__.constraints
    )
