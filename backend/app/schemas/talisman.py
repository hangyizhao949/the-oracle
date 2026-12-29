"""Contracts for the small, allowlisted Talisman Studio recommendation API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TalismanRecommendationRequest(BaseModel):
    intention: str = Field(min_length=1, max_length=500)

    @field_validator("intention")
    @classmethod
    def intention_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("intention must not be blank")
        return value


class TalismanModelOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["talisman-guidance-v1"]
    recipe_id: str
    composition_ids: list[str] = Field(min_length=2, max_length=2)
    language: Literal["zh", "en", "mixed"]
    intention_understanding: str = Field(min_length=1, max_length=240)
    recommendation_reason: str = Field(min_length=1, max_length=360)
    cultural_connection: str = Field(min_length=1, max_length=420)
    motif_guidance: str = Field(min_length=1, max_length=300)
    suggested_inscription: str = Field(min_length=1, max_length=40)
    inscription_meaning: str = Field(min_length=1, max_length=180)


class TalismanRecommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recipe_id: str
    composition_ids: list[str] = Field(min_length=1, max_length=2)
    label: str
    symbol: str
    hexagram_number: int
    line_structure: list[Literal["solid", "broken"]] = Field(min_length=6, max_length=6)
    explanation: str
    suggested_inscription: str
    source: Literal["openai_compatible", "mock-fallback"]
    review_status: Literal["draft-unreviewed"]
    schema_version: Literal["talisman-guidance-v1"] = "talisman-guidance-v1"
    language: Literal["zh", "en", "mixed"] = "en"
    intention_understanding: str = ""
    recommendation_reason: str = ""
    cultural_connection: str = ""
    motif_guidance: str = ""
    inscription_meaning: str = ""
    classical_quotation: str = ""
    source_attribution: str = ""
    modern_interpretation: str = ""
