"""Tradition taxonomy model."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.symbol import Symbol


class Tradition(Base):
    """A historical or interpretive tradition, optionally nested under another."""

    __tablename__ = "traditions"
    __table_args__ = (
        CheckConstraint("btrim(code) <> ''", name="ck_traditions_code_not_blank"),
        UniqueConstraint("code", name="uq_traditions_code"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    parent_tradition_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("traditions.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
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

    parent_tradition: Mapped[Tradition | None] = relationship(
        back_populates="child_traditions", remote_side="Tradition.id"
    )
    child_traditions: Mapped[list[Tradition]] = relationship(
        back_populates="parent_tradition"
    )
    symbols: Mapped[list[Symbol]] = relationship(back_populates="tradition")

    @validates("parent_tradition_id")
    def _validate_parent_id(self, _: str, parent_id: uuid.UUID | None) -> uuid.UUID | None:
        if parent_id is not None and parent_id == self.id:
            raise ValueError("A tradition cannot be its own parent.")
        return parent_id

    @validates("parent_tradition")
    def _validate_parent(
        self, _: str, parent: Tradition | None
    ) -> Tradition | None:
        if parent is self:
            raise ValueError("A tradition cannot be its own parent.")
        return parent
