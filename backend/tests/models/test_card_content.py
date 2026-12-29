from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.models.oracle_card import OracleCard
from app.schemas.card_content import OracleCardInterpretationContent


def _content() -> dict[str, object]:
    return {
        "card_essence": "A concise editorial essence.",
        "light": "Patience and composure.",
        "shadow": "Avoidance and rigidity.",
        "guidance": "Pause and identify what needs attention.",
        "reflection_question": "What deserves attention now?",
        "core_themes": ["Stillness", "Timing", "Boundaries"],
        "secondary_themes": ["Restraint", "Composure", "Appropriate Action"],
        "editorial_classification": {"light": "Original modern editorial interpretation."},
    }


def test_card_interpretation_content_validates_expected_shape() -> None:
    content = OracleCardInterpretationContent.model_validate(_content())

    assert content.card_essence == "A concise editorial essence."
    assert content.core_themes == ["Stillness", "Timing", "Boundaries"]


def test_card_interpretation_content_rejects_unknown_or_blank_fields() -> None:
    invalid = _content() | {"unexpected": "not allowed", "light": "  "}

    with pytest.raises(ValidationError):
        OracleCardInterpretationContent.model_validate(invalid)


def test_oracle_card_stores_validated_interpretation_content() -> None:
    card = OracleCard(
        slug="content-test",
        name="Content Test",
        interpretation_content=_content(),
    )

    assert card.interpretation_content["card_essence"] == "A concise editorial essence."
