"""Typed, evidence-aware relationships between symbols."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base
from app.models.enums import RelationshipType, SourceType, enum_values

if TYPE_CHECKING:
    from app.models.source import Source
    from app.models.symbol import Symbol


class SymbolRelationship(Base):
    __tablename__ = "symbol_relationships"
    __table_args__ = (
        CheckConstraint(
            "source_symbol_id <> target_symbol_id", name="ck_symbol_relationships_distinct_symbols"
        ),
        CheckConstraint(
            "relationship_type <> 'historical_connection' OR evidence_source_id IS NOT NULL",
            name="ck_symbol_relationships_historical_evidence",
        ),
        UniqueConstraint(
            "source_symbol_id", "target_symbol_id", "relationship_type",
            name="uq_symbol_relationships_typed_relation",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_symbol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("symbols.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_symbol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("symbols.id", ondelete="CASCADE"), nullable=False, index=True
    )
    relationship_type: Mapped[RelationshipType] = mapped_column(
        Enum(RelationshipType, name="relationship_type", native_enum=True, values_callable=enum_values),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_source_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sources.id", ondelete="RESTRICT"), nullable=True, index=True
    )

    source_symbol: Mapped[Symbol] = relationship(foreign_keys=[source_symbol_id], back_populates="outgoing_relationships")
    target_symbol: Mapped[Symbol] = relationship(foreign_keys=[target_symbol_id], back_populates="incoming_relationships")
    evidence_source: Mapped[Source | None] = relationship(back_populates="symbol_relationships")

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.validate_business_rules()

    def validate_business_rules(self) -> None:
        relationship_type = RelationshipType(self.relationship_type)
        if relationship_type is RelationshipType.HISTORICAL_CONNECTION:
            if self.evidence_source is None and self.evidence_source_id is None:
                raise ValueError("historical_connection requires an evidence source")
            if self.evidence_source is not None and self.evidence_source.source_type not in {
                SourceType.PRIMARY,
                SourceType.TRANSLATION,
                SourceType.SCHOLARLY,
            }:
                raise ValueError("historical_connection requires historical evidence source")
        if relationship_type in {
            RelationshipType.THEMATIC_COMPLEMENT,
            RelationshipType.THEMATIC_CONTRAST,
        } and not (self.description and self.description.strip()):
            raise ValueError("thematic relationships require an editorial description")

    @validates("evidence_source")
    def _validate_evidence_source(self, _: str, source: Source | None) -> Source | None:
        if (
            source is not None
            and RelationshipType(self.relationship_type) is RelationshipType.HISTORICAL_CONNECTION
            and SourceType(source.source_type)
            not in {SourceType.PRIMARY, SourceType.TRANSLATION, SourceType.SCHOLARLY}
        ):
            raise ValueError("historical_connection requires historical evidence source")
        return source
