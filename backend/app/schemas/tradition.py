"""Tradition response schemas."""

from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.schemas.common import APIModel, Page


class TraditionSummary(APIModel):
    id: UUID
    code: str
    name: str
    description: str | None = None
    parent_tradition_id: UUID | None = None


class TraditionDetail(TraditionSummary):
    child_traditions: list[TraditionSummary] = Field(default_factory=list)


TraditionPage = Page[TraditionSummary]
