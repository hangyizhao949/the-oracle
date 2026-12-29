"""Shared API response schemas and pagination primitives."""

from __future__ import annotations

from math import ceil
from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field

T = TypeVar("T")


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)


class PageParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class Page(APIModel, Generic[T]):
    """A bounded page with enough metadata for clients to navigate it."""

    items: list[T]
    page: int
    page_size: int
    total: int

    @computed_field
    @property
    def total_pages(self) -> int:
        return ceil(self.total / self.page_size) if self.total else 0


class SourceResponse(APIModel):
    id: UUID
    citation_key: str
    source_type: str
    title: str
    author: str | None = None
    publisher: str | None = None
    publication_year: int | None = None
    source_url: str | None = None
    language_code: str | None = None
    original_title: str | None = None
    translator_or_editor: str | None = None
    claim_supported: str
    evidence_review_status: str
    publication_status: str
    notes: str | None = None

    @computed_field
    @property
    def language(self) -> str | None:
        """Human-facing alias for the model's ISO language-code field."""
        return self.language_code


class RelationshipResponse(APIModel):
    id: UUID
    relationship_type: str
    classification: str
    description: str
    target_symbol_id: UUID
    target_symbol_slug: str
    target_symbol_name: str
    evidence_source: SourceResponse | None = None
