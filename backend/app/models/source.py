"""Citable source model for historical and interpretive claims."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import PublicationStatus, ReviewStatus, SourceType, enum_values

if TYPE_CHECKING:
    from app.models.relationship import SymbolRelationship
    from app.models.symbol_source import SymbolSource


class Source(Base):
    """A bibliographic source and the claim it supports."""

    __tablename__ = "sources"
    __table_args__ = (UniqueConstraint("citation_key", name="uq_sources_citation_key"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    citation_key: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[SourceType] = mapped_column(
        Enum(
            SourceType,
            name="source_type",
            native_enum=True,
            values_callable=enum_values,
        ),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str | None] = mapped_column(String(500), nullable=True)
    publisher: Mapped[str | None] = mapped_column(String(500), nullable=True)
    publication_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    language_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    original_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    translator_or_editor: Mapped[str | None] = mapped_column(String(500), nullable=True)
    claim_supported: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_review_status: Mapped[ReviewStatus] = mapped_column(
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
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    symbol_sources: Mapped[list[SymbolSource]] = relationship(
        back_populates="source", passive_deletes=True
    )
    symbol_relationships: Mapped[list[SymbolRelationship]] = relationship(
        back_populates="evidence_source", passive_deletes=True
    )
