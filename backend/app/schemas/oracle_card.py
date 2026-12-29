"""Fixed oracle-card response schemas, deliberately excluding reading text."""

from __future__ import annotations

from uuid import UUID
from pydantic import Field

from app.schemas.common import APIModel, Page


class CardSymbolResponse(APIModel):
    symbol_id: UUID
    slug: str
    canonical_name: str
    role: str
    display_order: int


class OracleCardSummary(APIModel):
    id: UUID
    slug: str
    name: str
    subtitle: str | None = None
    artwork_brief: str | None = None
    description: str | None = None
    publication_status: str | None = None


class OracleCardDetail(OracleCardSummary):
    symbols: list[CardSymbolResponse] = Field(default_factory=list)


OracleCardPage = Page[OracleCardSummary]
