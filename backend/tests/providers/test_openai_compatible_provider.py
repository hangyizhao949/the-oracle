from __future__ import annotations

import json
from uuid import uuid4

import pytest

from app.models.enums import SpreadPosition
from app.providers.openai_compatible import (
    OpenAICompatibleReadingProvider,
    ProviderOutputError,
)
from app.schemas.readings import CardProviderInput


def _cards() -> list[CardProviderInput]:
    return [
        CardProviderInput(
            card_id=uuid4(),
            card_title=f"Card {index}",
            symbol_label=f"Symbol {index}",
            tradition_name="Fixture Tradition",
            position=position,
            historical_evidence={"verified": True, "claim_supported": "Fixture claim only."},
            modern_interpretation={"text": "Approved modern editorial content.", "review_status": "reviewed"},
            editorial_content={"card_essence": "A fixture essence."},
        )
        for index, position in enumerate((SpreadPosition.ROOT, SpreadPosition.VEIL, SpreadPosition.WAY))
    ]


def _valid_payload(cards: list[CardProviderInput]) -> str:
    return json.dumps(
        {
            "cards": [
                {
                    "card_id": str(card.card_id),
                    "interpretation_text": " ".join(["A"] * 90),
                    "symbol_meaning": "A fixture meaning.",
                    "personal_connection": "A fixture connection.",
                    "light": "A fixture light.",
                    "shadow": "A fixture shadow.",
                    "guidance": "A fixture guidance.",
                    "reflection_question": "What will you notice?",
                    "oracle_verse": "A fixture verse.",
                }
                for card in cards
            ],
            "overall_reading": " ".join(["Overall"] * 170),
        }
    )


class _FakeCompletions:
    def __init__(self, content: str) -> None:
        self.content = content
        self.kwargs: dict[str, object] | None = None

    def create(self, **kwargs: object) -> object:
        self.kwargs = kwargs
        return type("Response", (), {"choices": [type("Choice", (), {"message": type("Message", (), {"content": self.content})()})()]})()


class _FakeClient:
    def __init__(self, content: str) -> None:
        self.chat = type("Chat", (), {"completions": _FakeCompletions(content)})()


def test_openai_compatible_provider_parses_strict_json_without_network() -> None:
    cards = _cards()
    client = _FakeClient(_valid_payload(cards))
    provider = OpenAICompatibleReadingProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=1000,
        prompt_version="test-prompt-v1",
        client=client,
    )

    output = provider.generate("What should I notice?", cards)

    assert [item.card_id for item in output.cards] == [card.card_id for card in cards]
    assert len(output.cards[0].interpretation_text.split()) == 90
    assert 150 <= len(output.overall_reading.split()) <= 200
    assert client.chat.completions.kwargs is not None
    assert client.chat.completions.kwargs["model"] == "test-model"
    assert "test-only" not in json.dumps(client.chat.completions.kwargs)
    messages = client.chat.completions.kwargs["messages"]
    assert "never invent facts" in messages[0]["content"]
    assert "approved_modern_editorial_content" in messages[1]["content"]
    assert "historical_evidence" in messages[1]["content"]


@pytest.mark.parametrize("content", ["not json", json.dumps({"cards": []})])
def test_openai_compatible_provider_rejects_malformed_or_incomplete_output(content: str) -> None:
    provider = OpenAICompatibleReadingProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=1000,
        prompt_version="test-prompt-v1",
        client=_FakeClient(content),
    )

    with pytest.raises(ProviderOutputError):
        provider.generate("Question", _cards())
