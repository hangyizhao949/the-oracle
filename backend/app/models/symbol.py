"""Symbol knowledge model with distinct historical and modern review states."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    HistoricalNameType,
    PublicationStatus,
    ReviewStatus,
    enum_values,
)

if TYPE_CHECKING:
    from app.models.oracle_card import CardSymbol
    from app.models.dimension import SymbolDimension
    from app.models.relationship import SymbolRelationship
    from app.models.symbol_source import SymbolSource
    from app.models.tradition import Tradition


class Symbol(Base):
    """A symbol situated in a particular tradition and evidence context."""

    __tablename__ = "symbols"
    __table_args__ = (
        CheckConstraint(
            "confidence >= 0 AND confidence <= 1", name="ck_symbols_confidence_range"
        ),
        UniqueConstraint("tradition_id", "slug", name="uq_symbols_tradition_slug"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    tradition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("traditions.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    canonical_name: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    historical_context: Mapped[str] = mapped_column(Text, nullable=False)
    primary_source_meaning: Mapped[str] = mapped_column(Text, nullable=False)
    misuse_constraints: Mapped[str] = mapped_column(Text, nullable=False)
    historical_name_status: Mapped[HistoricalNameType] = mapped_column(
        Enum(
            HistoricalNameType,
            name="historical_name_type",
            native_enum=True,
            values_callable=enum_values,
        ),
        nullable=False,
    )
    original_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    original_language_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    translated_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    translation_language_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    translation_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    modern_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    modern_interpretation: Mapped[str | None] = mapped_column(Text, nullable=True)
    modern_usage_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    relevant_themes: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    visual_motifs: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    historical_evidence_review_status: Mapped[ReviewStatus] = mapped_column(
        Enum(
            ReviewStatus,
            name="review_status",
            native_enum=True,
            values_callable=enum_values,
        ),
        nullable=False,
        default=ReviewStatus.UNREVIEWED,
        server_default=ReviewStatus.UNREVIEWED.value,
        index=True,
    )
    modern_interpretation_review_status: Mapped[ReviewStatus] = mapped_column(
        Enum(
            ReviewStatus,
            name="review_status",
            native_enum=True,
            values_callable=enum_values,
        ),
        nullable=False,
        default=ReviewStatus.UNREVIEWED,
        server_default=ReviewStatus.UNREVIEWED.value,
        index=True,
    )
    publication_status: Mapped[PublicationStatus] = mapped_column(
        Enum(
            PublicationStatus,
            name="publication_status",
            native_enum=True,
            values_callable=enum_values,
        ),
        nullable=False,
        default=PublicationStatus.DRAFT,
        server_default=PublicationStatus.DRAFT.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    version: Mapped[int] = mapped_column(default=1, server_default="1", nullable=False)

    tradition: Mapped[Tradition] = relationship(back_populates="symbols")
    symbol_dimensions: Mapped[list[SymbolDimension]] = relationship(
        back_populates="symbol", passive_deletes=True
    )
    symbol_sources: Mapped[list[SymbolSource]] = relationship(
        back_populates="symbol", passive_deletes=True
    )
    outgoing_relationships: Mapped[list[SymbolRelationship]] = relationship(
        foreign_keys="SymbolRelationship.source_symbol_id",
        back_populates="source_symbol",
        passive_deletes=True,
    )
    incoming_relationships: Mapped[list[SymbolRelationship]] = relationship(
        foreign_keys="SymbolRelationship.target_symbol_id",
        back_populates="target_symbol",
        passive_deletes=True,
    )
    card_symbols: Mapped[list[CardSymbol]] = relationship(
        back_populates="symbol", passive_deletes=True
    )
