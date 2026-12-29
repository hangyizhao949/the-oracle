"""Deterministic, source-safe mock reading provider."""

from __future__ import annotations

import hashlib

from app.schemas.readings import CardProviderInput, ProviderCardInterpretation, ProviderReadingOutput


class MockReadingProvider:
    name = "mock"
    version = "mock-v1"
    prompt_version = "mock-prompt-v1"

    def generate(self, question: str, cards: list[CardProviderInput]) -> ProviderReadingOutput:
        if len(cards) != 3 or len({card.card_id for card in cards}) != 3:
            raise ValueError("mock provider requires three distinct preselected cards")
        outputs = [self._card(question, card) for card in cards]
        overall = (
            f"This reading holds the question '{question}' as a reflective pattern rather than a prediction. "
            "The three positions form a movement from what is present, through what is obscured, toward what may be practiced. "
            "Each tradition contributes its own vocabulary and historical distance; none is being treated as interchangeable with another. "
            "The historical evidence included here remains distinct from contemporary symbolic language, and the creative reading is offered as an invitation to notice, not as an instruction to obey. "
            "Read the Root as the condition that deserves honest attention. Read the Veil as a tension, ambiguity, or unasked question. Read the Way as a possible experiment in awareness. "
            "Together, the cards suggest a conversation with your own judgment: keep what clarifies, question what overreaches, and let the reflection remain yours."
            " You may return to the spread later and notice different emphasis; that change is part of reflection, not evidence that the cards possess a fixed or supernatural answer."
        )
        return ProviderReadingOutput(cards=outputs, overall_reading=overall)

    def _card(self, question: str, card: CardProviderInput) -> ProviderCardInterpretation:
        digest = hashlib.sha256(f"{question}|{card.card_id}".encode()).hexdigest()[:8]
        interpretation = (
            f"In the {card.position.value} position, {card.card_title} speaks through {card.symbol_label} "
            f"within the {card.tradition_name} tradition. For the question '{question}', begin by noticing the quality of attention this image invites. "
            "This is a creative interpretation, not a historical claim or a prediction. Let the card name a pattern you can examine in lived experience. "
            "The useful movement is small: pause, identify what is actually known, and choose one reflective action that preserves your agency. "
            "If the image feels resistant, keep that resistance in the conversation rather than forcing a neat answer. "
            f"Use this card as a prompt for honest observation, marked by the key {digest}, and allow the other positions to complicate its first impression."
        )
        return ProviderCardInterpretation(
            card_id=card.card_id,
            interpretation_text=interpretation,
            symbol_meaning=f"A reflective meaning associated with {card.symbol_label}, kept distinct from historical evidence.",
            personal_connection=f"Consider where the question already touches your experience of {card.tradition_name}'s symbolic vocabulary.",
            light="Clarity, patience, and a constructive willingness to observe.",
            shadow="Overconfidence, projection, or treating a symbol as a fixed answer.",
            guidance="Try one small, reversible act of attention and evaluate it for yourself.",
            reflection_question=f"What changes when you sit with {card.symbol_label} without demanding certainty?",
            oracle_verse=f"Where the {card.position.value} rests, let the question breathe; {card.symbol_label} keeps the threshold open.",
        )
