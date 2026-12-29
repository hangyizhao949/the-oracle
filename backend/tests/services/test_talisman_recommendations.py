from __future__ import annotations

import pytest

from app.services.talisman_recommendations import (
    RECIPE_CATALOG,
    detect_language,
    fallback_recommendation,
    validate_recommendation,
)


def test_catalog_contains_six_recipes_and_two_compositions_each() -> None:
    assert len(RECIPE_CATALOG) == 6
    assert all(len(item.composition_ids) == 2 for item in RECIPE_CATALOG.values())
    assert all(item.review_status == "draft-unreviewed" for item in RECIPE_CATALOG.values())


def test_fallback_recommendation_is_allowlisted_and_explicitly_fallback() -> None:
    result = fallback_recommendation("I want to protect my energy")

    assert result.recipe_id == "protection-gen-52"
    assert result.source == "mock-fallback"
    assert result.composition_ids == ["mountain-sanctuary", "quiet-shelter"]


def test_fallback_recommendation_understands_chinese_intentions() -> None:
    result = fallback_recommendation("无法工作的焦虑")

    assert result.recipe_id == "patience-jian-53"
    assert result.source == "mock-fallback"
    assert "无法工作的焦虑" in result.explanation


def test_fallback_recommendation_understands_stable_relationship_intention() -> None:
    assert fallback_recommendation("我希望拥有一段稳定的感情").recipe_id == "connection-xian-31"


@pytest.mark.parametrize(
    ("intention", "recipe_id"),
    [
        ("我想换工作，换一个方向", "transformation-ge-49"),
        ("我愿意等待事情自然展开", "patience-jian-53"),
        ("我想重新开始", "renewal-fu-24"),
    ],
)
def test_fallback_recommendation_keeps_chinese_intentions_distinct(intention: str, recipe_id: str) -> None:
    assert fallback_recommendation(intention).recipe_id == recipe_id


def test_provider_result_cannot_introduce_unknown_recipe_or_composition() -> None:
    with pytest.raises(ValueError, match="unknown recipe"):
        validate_recommendation({"recipe_id": "invented", "composition_ids": ["unknown"]})


def test_fallback_contains_structured_guidance_and_canonical_provenance() -> None:
    result = fallback_recommendation("我最近对自己的未来感到迷茫")

    assert result.language == "zh"
    assert result.schema_version == "talisman-guidance-v1"
    assert result.intention_understanding.startswith("我把你的问题理解为")
    assert result.classical_quotation == RECIPE_CATALOG[result.recipe_id].classical_quotation
    assert result.source_attribution == RECIPE_CATALOG[result.recipe_id].source_attribution_zh
    assert result.review_status == "draft-unreviewed"


def test_chinese_fallback_localizes_editorial_and_source_layers_without_reusing_quote() -> None:
    result = fallback_recommendation("我有很多想做的事情，却总是无法坚持完成")

    assert result.language == "zh"
    assert result.source == "mock-fallback"
    assert "当代编辑解读" in result.modern_interpretation
    assert "草稿/未审核" in result.source_attribution
    assert result.suggested_inscription != result.classical_quotation
    assert "古代引文" in result.inscription_meaning


def test_language_detection_handles_english_chinese_and_mixed_input() -> None:
    assert detect_language("I need a new direction") == "en"
    assert detect_language("我需要一个新的方向") == "zh"
    assert detect_language("我 need a new direction") == "mixed"


def test_provider_language_must_match_the_intention_language() -> None:
    payload = {
        "schema_version": "talisman-guidance-v1",
        "recipe_id": "patience-jian-53",
        "composition_ids": ["long-journey", "still-waters"],
        "language": "en",
        "intention_understanding": "I hear this question.",
        "recommendation_reason": "A specific reason.",
        "cultural_connection": "A cultural connection.",
        "motif_guidance": "A motif connection.",
        "suggested_inscription": "Keep moving gently",
        "inscription_meaning": "Original personal writing.",
    }

    with pytest.raises(ValueError, match="language"):
        validate_recommendation(payload, intention="我希望慢慢改变")


def test_provider_cannot_relabel_a_historical_excerpt_as_a_personal_inscription() -> None:
    payload = {
        "schema_version": "talisman-guidance-v1",
        "recipe_id": "growth-sheng-46",
        "composition_ids": ["steady-growth", "rising-beyond"],
        "language": "zh",
        "intention_understanding": "我听见了这个问题。",
        "recommendation_reason": "这是一个具体的反思角度。",
        "cultural_connection": "历史层与现代编辑层保持分开。",
        "motif_guidance": "竹与山是原创视觉隐喻。",
        "suggested_inscription": "積小以高大",
        "inscription_meaning": "原创个人题词。",
    }

    with pytest.raises(ValueError, match="historical quotation"):
        validate_recommendation(payload, intention="我希望慢慢发展")
