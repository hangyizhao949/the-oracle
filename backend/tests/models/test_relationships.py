from __future__ import annotations

import uuid

import pytest
from sqlalchemy import CheckConstraint, ForeignKeyConstraint, PrimaryKeyConstraint, UniqueConstraint, inspect
from sqlalchemy.dialects.postgresql import UUID

from app.models.dimension import InterpretationDimension, SymbolDimension
from app.models.enums import (
    DimensionRelevance,
    RelationshipType,
    SourceRelationshipType,
    SourceType,
)
from app.models.relationship import SymbolRelationship
from app.models.source import Source
from app.models.symbol import Symbol
from app.models.symbol_source import SymbolSource


def test_interpretation_dimension_has_unique_code_and_required_taxonomy_fields() -> None:
    table = InterpretationDimension.__table__
    assert isinstance(inspect(InterpretationDimension).columns.id.type, UUID)
    assert not inspect(InterpretationDimension).columns.code.nullable
    assert not inspect(InterpretationDimension).columns.name.nullable
    assert not inspect(InterpretationDimension).columns.description.nullable
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_interpretation_dimensions_code"
        for constraint in table.constraints
    )


def test_symbol_dimension_is_composite_association_with_relevance_and_rationale() -> None:
    table = SymbolDimension.__table__
    pk = next(c for c in table.constraints if isinstance(c, PrimaryKeyConstraint))
    assert {column.name for column in pk.columns} == {"symbol_id", "dimension_id"}
    assert inspect(SymbolDimension).columns.relevance.type.enum_class is DimensionRelevance
    assert not inspect(SymbolDimension).columns.rationale.nullable
    assert {fk.target_fullname for fk in table.foreign_keys} == {
        "symbols.id",
        "interpretation_dimensions.id",
    }


def test_symbol_source_is_composite_association_with_source_relationship_enum() -> None:
    table = SymbolSource.__table__
    pk = next(c for c in table.constraints if isinstance(c, PrimaryKeyConstraint))
    assert {column.name for column in pk.columns} == {"symbol_id", "source_id"}
    assert inspect(SymbolSource).columns.relationship_type.type.enum_class is SourceRelationshipType
    assert inspect(SymbolSource).columns.relationship_type.type.enums == [
        "historical_evidence",
        "translation_evidence",
        "modern_interpretation",
        "contextual_reference",
    ]
    assert inspect(SymbolSource).columns.association_notes.nullable


def test_symbol_relationship_has_distinct_symbols_and_unique_typed_relation() -> None:
    table = SymbolRelationship.__table__
    assert inspect(SymbolRelationship).columns.relationship_type.type.enum_class is RelationshipType
    assert inspect(SymbolRelationship).columns.evidence_source_id.nullable
    assert {fk.target_fullname for fk in table.foreign_keys} == {"symbols.id", "sources.id"}
    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "ck_symbol_relationships_distinct_symbols"
        for constraint in table.constraints
    )
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_symbol_relationships_typed_relation"
        and {column.name for column in constraint.columns}
        == {"source_symbol_id", "target_symbol_id", "relationship_type"}
        for constraint in table.constraints
    )


def test_historical_connection_requires_evidence_source_at_database_level() -> None:
    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "ck_symbol_relationships_historical_evidence"
        and "evidence_source_id" in str(constraint.sqltext)
        for constraint in SymbolRelationship.__table__.constraints
    )


def test_historical_connection_application_validation_rejects_non_evidence_source() -> None:
    source = Source(
        citation_key="modern",
        source_type=SourceType.MODERN_INTERPRETATION,
        title="Modern reading",
        claim_supported="A modern claim.",
    )
    with pytest.raises(ValueError, match="historical_connection"):
        SymbolRelationship(
            source_symbol_id=uuid.uuid4(),
            target_symbol_id=uuid.uuid4(),
            relationship_type=RelationshipType.HISTORICAL_CONNECTION,
            description="Historical link.",
            evidence_source=source,
        )


def test_thematic_relationship_requires_editorial_description() -> None:
    with pytest.raises(ValueError, match="description"):
        SymbolRelationship(
            source_symbol_id=uuid.uuid4(),
            target_symbol_id=uuid.uuid4(),
            relationship_type=RelationshipType.THEMATIC_COMPLEMENT,
        )


def test_historical_connection_string_value_rejects_modern_interpretation_source() -> None:
    source = Source(
        citation_key="modern-string",
        source_type=SourceType.MODERN_INTERPRETATION,
        title="Modern reading",
        claim_supported="A modern claim.",
    )
    with pytest.raises(ValueError, match="historical_connection"):
        SymbolRelationship(
            source_symbol_id=uuid.uuid4(),
            target_symbol_id=uuid.uuid4(),
            relationship_type="historical_connection",
            description="Historical link.",
            evidence_source=source,
        )


def test_cascade_parent_relationships_use_passive_deletes() -> None:
    assert inspect(Symbol).relationships.symbol_dimensions.passive_deletes is True
    assert inspect(Symbol).relationships.symbol_sources.passive_deletes is True
    assert inspect(Symbol).relationships.outgoing_relationships.passive_deletes is True
    assert inspect(Symbol).relationships.incoming_relationships.passive_deletes is True
    assert inspect(InterpretationDimension).relationships.symbol_dimensions.passive_deletes is True
    assert inspect(Source).relationships.symbol_sources.passive_deletes is True
    assert inspect(Source).relationships.symbol_relationships.passive_deletes is True
