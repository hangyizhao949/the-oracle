"""Validated reusable editorial content for Oracle Cards."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class OracleCardInterpretationContent(BaseModel):
    """Fixed editorial content, distinct from per-Reading generated text."""

    model_config = ConfigDict(extra="forbid")

    card_essence: str = Field(min_length=1)
    light: str = Field(min_length=1)
    shadow: str = Field(min_length=1)
    guidance: str = Field(min_length=1)
    reflection_question: str = Field(min_length=1)
    core_themes: list[str] = Field(min_length=1)
    secondary_themes: list[str] = Field(min_length=1)
    editorial_classification: dict[str, str] = Field(min_length=1)

    @field_validator("card_essence", "light", "shadow", "guidance", "reflection_question")
    @classmethod
    def non_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("editorial content text must not be blank")
        return value

    @field_validator("core_themes", "secondary_themes")
    @classmethod
    def non_blank_themes(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]
        if not cleaned or any(not value for value in cleaned):
            raise ValueError("themes must contain non-blank strings")
        return cleaned

    @field_validator("editorial_classification")
    @classmethod
    def non_blank_classifications(cls, values: dict[str, str]) -> dict[str, str]:
        if not values or any(not key.strip() or not value.strip() for key, value in values.items()):
            raise ValueError("editorial classifications must contain non-blank keys and values")
        return {key.strip(): value.strip() for key, value in values.items()}
