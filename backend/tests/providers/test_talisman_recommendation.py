from __future__ import annotations

import json

import pytest

from app.providers.talisman_recommendation import (
    ProviderRecommendationError,
    OpenAICompatibleRecommendationProvider,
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


def _valid_payload() -> dict[str, object]:
    return {
        "schema_version": "talisman-guidance-v1",
        "recipe_id": "patience-jian-53",
        "composition_ids": ["long-journey", "still-waters"],
        "language": "en",
        "intention_understanding": "I hear the question clearly.",
        "recommendation_reason": "Patience gives this question a reflective frame.",
        "cultural_connection": "The supplied historical layer is kept distinct from modern editorial writing.",
        "motif_guidance": "A long horizon can hold gradual movement.",
        "suggested_inscription": "Let the path unfold",
        "inscription_meaning": "Original personal writing, not an ancient quotation.",
    }


def test_recommendation_provider_validates_allowlisted_json_without_network() -> None:
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=300,
        client=_FakeClient(json.dumps(_valid_payload())),
    )

    result = provider.generate("Synthetic patience prompt")

    assert result.recipe_id == "patience-jian-53"
    assert result.source == "openai_compatible"


def test_recommendation_provider_accepts_a_fenced_json_object_without_relaxing_schema() -> None:
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=300,
        client=_FakeClient(f"```json\n{json.dumps(_valid_payload())}\n```\n"),
    )

    result = provider.generate("Synthetic patience prompt")

    assert result.source == "openai_compatible"


def test_provider_enables_json_mode_only_for_known_supported_hosts() -> None:
    client = _FakeClient(json.dumps(_valid_payload()))
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://api.deepseek.com/v1",
        model="deepseek-chat",
        timeout_seconds=3,
        max_tokens=300,
        client=client,
    )

    provider.generate("Synthetic patience prompt")

    assert client.chat.completions.kwargs["response_format"] == {"type": "json_object"}


@pytest.mark.parametrize("content", ["not json", json.dumps({**_valid_payload(), "recipe_id": "made-up"}), json.dumps({**_valid_payload(), "suggested_inscription": ""})])
def test_recommendation_provider_rejects_invalid_output(content: str) -> None:
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=300,
        client=_FakeClient(content),
    )

    with pytest.raises(ProviderRecommendationError):
        provider.generate("Question")


def test_provider_cannot_supply_fabricated_historical_quotation() -> None:
    payload = {**_valid_payload(), "classical_quotation": "Invented ancient quote"}
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=300,
        client=_FakeClient(json.dumps(payload)),
    )

    with pytest.raises(ProviderRecommendationError):
        provider.generate("Synthetic patience prompt")


def test_provider_prompt_requests_input_language_and_personal_context() -> None:
    payload = {**_valid_payload(), "language": "zh"}
    provider = OpenAICompatibleRecommendationProvider(
        api_key="test-only",
        base_url="https://example.invalid/v1",
        model="test-model",
        timeout_seconds=3,
        max_tokens=300,
        client=_FakeClient(json.dumps(payload)),
    )

    provider.generate("示例：慢慢找到方向")
    messages = provider.client.chat.completions.kwargs["messages"]
    system = messages[0]["content"]
    assert "Simplified Chinese" in system
    assert "Do not invent or alter quotations" in system
    assert "specific concern" in system
