"""Fixed identity metadata for oracle cards and their symbol associations."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Index, String, Text, UniqueConstraint, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base
from app.models.enums import CardRole, PublicationStatus, enum_values
from app.schemas.card_content import OracleCardInterpretationContent

if TYPE_CHECKING:
    from app.models.symbol import Symbol


class OracleCard(Base):
    """An oracle card's stable identity and editorial lifecycle metadata."""

    __tablename__ = "oracle_cards"
    __table_args__ = (UniqueConstraint("slug", name="uq_oracle_cards_slug"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(500), nullable=True)
    artwork_brief: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    interpretation_content: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    publication_status: Mapped[PublicationStatus] = mapped_column(
        Enum(PublicationStatus, name="publication_status", native_enum=True, values_callable=enum_values),
        nullable=False,
        default=PublicationStatus.DRAFT,
        server_default=PublicationStatus.DRAFT.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    version: Mapped[int] = mapped_column(default=1, server_default="1", nullable=False)

    card_symbols: Mapped[list[CardSymbol]] = relationship(
        back_populates="card", passive_deletes=True
    )

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.validate_business_rules()

    def validate_business_rules(self) -> None:
        """Enforce the application-level cap on supporting symbols."""
        supporting_count = sum(
            CardRole(association.role) is CardRole.SUPPORTING
            for association in self.card_symbols
        )
        if supporting_count > 2:
            raise ValueError("an oracle card may have at most two supporting symbols")

    @validates("interpretation_content")
    def _validate_interpretation_content(
        self, _: str, content: dict | None
    ) -> dict | None:
        if content is None:
            return None
        return OracleCardInterpretationContent.model_validate(content).model_dump()

    @validates("card_symbols")
    def _validate_card_symbol(self, _: str, association: CardSymbol) -> CardSymbol:
        if CardRole(association.role) is CardRole.SUPPORTING:
            supporting_count = sum(
                CardRole(existing.role) is CardRole.SUPPORTING
                for existing in self.card_symbols
            )
            if supporting_count >= 2:
                raise ValueError("an oracle card may have at most two supporting symbols")
        return association


class CardSymbol(Base):
    """Many-to-many association between an oracle card and a symbol."""

    __tablename__ = "card_symbols"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0", name="ck_card_symbols_display_order_nonnegative"
        ),
        UniqueConstraint("card_id", "display_order", name="uq_card_symbols_display_order"),
        Index(
            "uq_card_symbols_one_primary",
            "card_id",
            unique=True,
            postgresql_where=text("role = 'primary'"),
        ),
    )

    card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("oracle_cards.id", ondelete="CASCADE"), primary_key=True
    )
    symbol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("symbols.id", ondelete="CASCADE"), primary_key=True
    )
    role: Mapped[CardRole] = mapped_column(
        Enum(CardRole, name="card_role", native_enum=True, values_callable=enum_values),
        nullable=False,
    )
    display_order: Mapped[int] = mapped_column(nullable=False)

    card: Mapped[OracleCard] = relationship(back_populates="card_symbols", passive_deletes=True)
    symbol: Mapped[Symbol] = relationship(back_populates="card_symbols", passive_deletes=True)

    @validates("role")
    def _validate_role(self, _: str, role: CardRole) -> CardRole:
        role = CardRole(role)
        if role is CardRole.SUPPORTING and self.card is not None:
            supporting_count = sum(
                existing is not self
                and CardRole(existing.role) is CardRole.SUPPORTING
                for existing in self.card.card_symbols
            )
            if supporting_count >= 2:
                raise ValueError("an oracle card may have at most two supporting symbols")
        return role


# Descriptive alias for callers that prefer the association's full name.
OracleCardSymbol = CardSymbol
