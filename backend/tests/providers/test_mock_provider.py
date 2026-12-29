from __future__ import annotations

from uuid import uuid4

from app.models.enums import SpreadPosition
from app.providers.mock import MockReadingProvider
from app.schemas.readings import CardProviderInput


def _card(position: SpreadPosition) -> CardProviderInput:
    return CardProviderInput(
        card_id=uuid4(),
        card_title="Test Card",
        symbol_label="Test Symbol",
        tradition_name="Test Tradition",
        position=position,
        historical_evidence={"verified": False},
        modern_interpretation={"text": "A modern interpretation", "review_status": "reviewed"},
    )


def test_mock_provider_is_deterministic_and_preserves_card_order() -> None:
    provider = MockReadingProvider()
    cards = [_card(SpreadPosition.ROOT), _card(SpreadPosition.VEIL), _card(SpreadPosition.WAY)]
    first = provider.generate("What should I notice?", cards)
    second = provider.generate("What should I notice?", cards)

    assert first == second
    assert [item.card_id for item in first.cards] == [item.card_id for item in cards]
    assert all(len(item.interpretation_text.split()) >= 80 for item in first.cards)
    assert 150 <= len(first.overall_reading.split()) <= 200

