"""Public symbol response schemas; historical and modern claims stay separate."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID
from pydantic import Field

from app.schemas.common import APIModel, Page, RelationshipResponse, SourceResponse
from app.schemas.tradition import TraditionSummary


class HistoricalEvidence(APIModel):
    historical_context: str
    original_name: str | None = None
    original_language_code: str | None = None
    translated_name: str | None = None
    translation_language_code: str | None = None
    translation_notes: str | None = None
    primary_source_meaning: str
    historical_name_status: str
    review_status: str


class ModernInterpretation(APIModel):
    modern_name: str | None = None
    modern_interpretation: str | None = None
    modern_usage_notes: str | None = None
    relevant_themes: list[str] | None = None
    visual_motifs: list[str] | None = None
    confidence: Decimal | None = None
    review_status: str


class CulturalSafety(APIModel):
    misuse_constraints: str


class SymbolSummary(APIModel):
    id: UUID
    slug: str
    canonical_name: str
    category: str
    tradition: TraditionSummary


class SymbolDetail(SymbolSummary):
    historical_evidence: HistoricalEvidence
    modern_interpretation: ModernInterpretation
    cultural_safety: CulturalSafety
    sources: list[SourceResponse] = Field(default_factory=list)
    relationships: list[RelationshipResponse] = Field(default_factory=list)


SymbolPage = Page[SymbolSummary]
