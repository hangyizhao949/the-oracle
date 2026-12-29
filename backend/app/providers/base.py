"""Provider boundary independent of card drawing and persistence."""

from __future__ import annotations

from typing import Protocol

from app.schemas.readings import CardProviderInput, ProviderReadingOutput


class ReadingProvider(Protocol):
    name: str
    version: str
    prompt_version: str

    def generate(self, question: str, cards: list[CardProviderInput]) -> ProviderReadingOutput:
        """Generate text for already-selected cards; never select cards."""
