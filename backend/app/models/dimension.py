"""Interpretive dimensions and their symbol associations."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import DimensionRelevance, enum_values

if TYPE_CHECKING:
    from app.models.symbol import Symbol


class InterpretationDimension(Base):
    __tablename__ = "interpretation_dimensions"
    __table_args__ = (UniqueConstraint("code", name="uq_interpretation_dimensions_code"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    version: Mapped[int] = mapped_column(default=1, server_default="1", nullable=False)

    symbol_dimensions: Mapped[list[SymbolDimension]] = relationship(
        back_populates="dimension", passive_deletes=True
    )


class SymbolDimension(Base):
    __tablename__ = "symbol_dimensions"

    symbol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("symbols.id", ondelete="CASCADE"), primary_key=True
    )
    dimension_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("interpretation_dimensions.id", ondelete="CASCADE"), primary_key=True
    )
    relevance: Mapped[DimensionRelevance] = mapped_column(
        Enum(DimensionRelevance, name="dimension_relevance", native_enum=True, values_callable=enum_values),
        nullable=False,
    )
    rationale: Mapped[str] = mapped_column(Text, nullable=False)

    symbol: Mapped[Symbol] = relationship(back_populates="symbol_dimensions")
    dimension: Mapped[InterpretationDimension] = relationship(back_populates="symbol_dimensions")
