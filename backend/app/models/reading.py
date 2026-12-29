"""Persisted reading records and immutable card-draw presentation snapshots."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base
from app.knowledge.releases import validate_knowledge_version
from app.models.enums import CardRole, ReadingSelectionMode, ReadingStatus, SpreadPosition, enum_values

if TYPE_CHECKING:
    from app.models.oracle_card import OracleCard


class Reading(Base):
    """A generated reading pinned to one explicit knowledge release.

    Application services must call ``ensure_reading_mutable`` before changing or
    deleting a row. PostgreSQL triggers in migration 0005 provide the same
    invariant for direct SQL and other writers.
    """

    __tablename__ = "readings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question: Mapped[str | None] = mapped_column(Text, nullable=True)
    selection_mode: Mapped[ReadingSelectionMode | None] = mapped_column(
        Enum(ReadingSelectionMode, name="reading_selection_mode", native_enum=True, values_callable=enum_values),
        nullable=True,
    )
    knowledge_version: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    provider_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    provider_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    overall_reading: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ReadingStatus] = mapped_column(
        Enum(ReadingStatus, name="reading_status", native_enum=True, values_callable=enum_values),
        nullable=False,
        default=ReadingStatus.IN_PROGRESS,
        server_default=ReadingStatus.IN_PROGRESS.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    draws: Mapped[list[ReadingCardDraw]] = relationship(
        back_populates="reading", passive_deletes=True, cascade="all, delete-orphan"
    )
    traditions: Mapped[list[ReadingTradition]] = relationship(
        back_populates="reading", passive_deletes=True, cascade="all, delete-orphan"
    )

    def __init__(self, **kwargs: object) -> None:
        kwargs.setdefault("status", ReadingStatus.IN_PROGRESS)
        super().__init__(**kwargs)

    @validates("knowledge_version")
    def _validate_knowledge_version(self, _: str, version: str) -> str:
        return validate_knowledge_version(version)

    @validates("status")
    def _validate_status(self, _: str, status: ReadingStatus) -> ReadingStatus:
        return ReadingStatus(status)

    @validates("selection_mode")
    def _validate_selection_mode(self, _: str, mode: ReadingSelectionMode | None) -> ReadingSelectionMode | None:
        return None if mode is None else ReadingSelectionMode(mode)


class ReadingTradition(Base):
    """Immutable tradition selection snapshot for a Reading."""

    __tablename__ = "reading_traditions"
    __table_args__ = (UniqueConstraint("reading_id", "tradition_id", name="uq_reading_traditions_pair"),)

    reading_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("readings.id", ondelete="CASCADE"), primary_key=True
    )
    tradition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("traditions.id", ondelete="RESTRICT"), primary_key=True
    )
    role: Mapped[CardRole] = mapped_column(
        Enum(CardRole, name="card_role", native_enum=True, values_callable=enum_values), nullable=False
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)

    reading: Mapped[Reading] = relationship(back_populates="traditions", passive_deletes=True)


class ReadingCardDraw(Base):
    """One card in a reading, with all user-facing text snapshotted at draw time."""

    __tablename__ = "reading_card_draws"
    __table_args__ = (
        CheckConstraint(
            "spread_position_code IN ('root', 'veil', 'way')",
            name="ck_reading_card_draws_spread_position_code",
        ),
        CheckConstraint("draw_order >= 0", name="ck_reading_card_draws_draw_order_nonnegative"),
        UniqueConstraint("reading_id", "draw_order", name="uq_reading_card_draws_reading_draw_order"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reading_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("readings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("oracle_cards.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    contributing_tradition_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("traditions.id", ondelete="RESTRICT"), nullable=True, index=True
    )
    draw_order: Mapped[int] = mapped_column(Integer, nullable=False)
    spread_position_code: Mapped[SpreadPosition] = mapped_column(
        Enum(SpreadPosition, name="spread_position", native_enum=False, values_callable=enum_values), nullable=False
    )
    status: Mapped[ReadingStatus] = mapped_column(
        Enum(ReadingStatus, name="reading_status", native_enum=True, values_callable=enum_values),
        nullable=False,
        default=ReadingStatus.IN_PROGRESS,
        server_default=ReadingStatus.IN_PROGRESS.value,
        index=True,
    )
    oracle_verse: Mapped[str] = mapped_column(Text, nullable=False)
    interpretation_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    symbol_meaning: Mapped[str] = mapped_column(Text, nullable=False)
    personal_connection: Mapped[str] = mapped_column(Text, nullable=False)
    light: Mapped[str] = mapped_column(Text, nullable=False)
    shadow: Mapped[str] = mapped_column(Text, nullable=False)
    guidance: Mapped[str] = mapped_column(Text, nullable=False)
    reflection_question: Mapped[str] = mapped_column(Text, nullable=False)
    card_title_snapshot: Mapped[str] = mapped_column(String(500), nullable=False)
    symbol_label_snapshot: Mapped[str] = mapped_column(String(500), nullable=False)
    presentation_snapshot: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    reading: Mapped[Reading] = relationship(back_populates="draws", passive_deletes=True)
    card: Mapped[OracleCard] = relationship(passive_deletes=True)

    @validates("spread_position_code")
    def _validate_spread_position(self, _: str, position: SpreadPosition) -> SpreadPosition:
        return SpreadPosition(position)

    @validates("status")
    def _validate_status(self, _: str, status: ReadingStatus) -> ReadingStatus:
        return ReadingStatus(status)

    def __init__(self, **kwargs: object) -> None:
        kwargs.setdefault("status", ReadingStatus.IN_PROGRESS)
        super().__init__(**kwargs)
