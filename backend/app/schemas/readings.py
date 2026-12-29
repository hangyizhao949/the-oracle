"""Phase 2A reading request and provider contracts."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import ReadingSelectionMode, SpreadPosition


class ReadingCreateRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    mode: ReadingSelectionMode
    tradition_ids: list[UUID] | None = Field(default=None, max_length=3)

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("question must not be blank")
        return value.strip()


class CardProviderInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    card_id: UUID
    card_title: str
    symbol_label: str
    tradition_name: str
    position: SpreadPosition
    historical_evidence: dict
    modern_interpretation: dict
    editorial_content: dict | None = None


class CardInterpretation(BaseModel):
    card_id: UUID
    interpretation_text: str
    symbol_meaning: str
    personal_connection: str
    light: str
    shadow: str
    guidance: str
    reflection_question: str
    oracle_verse: str


class ProviderCardInterpretation(CardInterpretation):
    model_config = ConfigDict(extra="forbid")

    interpretation_text: str = Field(min_length=1)
    symbol_meaning: str = Field(min_length=1)
    personal_connection: str = Field(min_length=1)
    light: str = Field(min_length=1)
    shadow: str = Field(min_length=1)
    guidance: str = Field(min_length=1)
    reflection_question: str = Field(min_length=1)
    oracle_verse: str = Field(min_length=1)

    @field_validator("interpretation_text")
    @classmethod
    def interpretation_length(cls, value: str) -> str:
        words = len(value.split())
        if not 80 <= words <= 120:
            raise ValueError("card interpretation must contain 80–120 words")
        return value

    @field_validator(
        "symbol_meaning",
        "personal_connection",
        "light",
        "shadow",
        "guidance",
        "reflection_question",
        "oracle_verse",
    )
    @classmethod
    def non_blank_generated_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("generated reading fields must not be blank")
        return value


class ProviderReadingOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cards: list[ProviderCardInterpretation] = Field(min_length=3, max_length=3)
    overall_reading: str = Field(min_length=1)

    @field_validator("cards")
    @classmethod
    def exactly_three_distinct_cards(cls, values: list[CardInterpretation]) -> list[CardInterpretation]:
        if len({item.card_id for item in values}) != 3:
            raise ValueError("provider output must contain three distinct cards")
        return values

    @field_validator("overall_reading")
    @classmethod
    def overall_length(cls, value: str) -> str:
        words = len(value.split())
        if not 150 <= words <= 200:
            raise ValueError("overall reading must contain 150–200 words")
        return value


class ReadingTraditionResponse(BaseModel):
    tradition_id: UUID
    role: str
    display_order: int


class ReadingCardResponse(CardInterpretation):
    position: SpreadPosition
    card_title: str
    symbol_label: str
    contributing_tradition_id: UUID


class ReadingResponse(BaseModel):
    id: UUID
    question: str
    mode: ReadingSelectionMode
    knowledge_version: str
    provider_name: str
    provider_version: str
    overall_reading: str
    traditions: list["ReadingTraditionResponse"]
    cards: list[ReadingCardResponse]
