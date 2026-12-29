"""Association between symbols and their supporting sources."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import SourceRelationshipType, enum_values

if TYPE_CHECKING:
    from app.models.source import Source
    from app.models.symbol import Symbol


class SymbolSource(Base):
    __tablename__ = "symbol_sources"

    symbol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("symbols.id", ondelete="CASCADE"), primary_key=True
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True
    )
    relationship_type: Mapped[SourceRelationshipType] = mapped_column(
        Enum(SourceRelationshipType, name="symbol_source_relationship_type", native_enum=True, values_callable=enum_values),
        nullable=False,
    )
    association_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    symbol: Mapped[Symbol] = relationship(back_populates="symbol_sources")
    source: Mapped[Source] = relationship(back_populates="symbol_sources")
