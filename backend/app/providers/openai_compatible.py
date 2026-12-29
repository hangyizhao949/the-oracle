"""OpenAI-compatible chat-completions provider with local output validation."""

from __future__ import annotations

import json
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from app.providers.base import ReadingProvider
from app.schemas.readings import CardProviderInput, ProviderReadingOutput


class ProviderOutputError(ValueError):
    """The provider response was unavailable or did not match our contract."""


class OpenAICompatibleReadingProvider(ReadingProvider):
    name = "openai_compatible"

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: float,
        max_tokens: int,
        prompt_version: str,
        client: Any | None = None,
    ) -> None:
        self.version = model
        self.prompt_version = prompt_version
        self.model = model
        self.max_tokens = max_tokens
        self.client = client or OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
            max_retries=0,
        )

    def generate(self, question: str, cards: list[CardProviderInput]) -> ProviderReadingOutput:
        if len(cards) != 3 or len({card.card_id for card in cards}) != 3:
            raise ProviderOutputError("provider requires three distinct preselected cards")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._system_prompt(),
                    },
                    {
                        "role": "user",
                        "content": self._user_prompt(question, cards),
                    },
                ],
                max_tokens=self.max_tokens,
            )
            content = response.choices[0].message.content
            if not content:
                raise ProviderOutputError("provider returned empty content")
            payload = json.loads(content)
            return ProviderReadingOutput.model_validate(payload)
        except ProviderOutputError:
            raise
        except (json.JSONDecodeError, IndexError, KeyError, TypeError, ValidationError) as exc:
            raise ProviderOutputError("provider returned invalid structured output") from exc
        except Exception as exc:
            raise ProviderOutputError("provider request failed") from exc

    @staticmethod
    def _system_prompt() -> str:
        return (
            "You create a reflective Oracle reading from three preselected cards. "
            "Return one JSON object with exactly the keys cards and overall_reading. "
            "Do not select, replace, reorder, or rename cards. Historical evidence is reference material only: "
            "never invent facts, quotations, citations, dates, translations, or cultural correspondences. "
            "Keep verified evidence, approved modern editorial interpretation, personalized guidance, and creative language distinct. "
            "Do not present modern psychology as ancient teaching, make deterministic predictions, or write an Oracle Verse back to card data. "
            "Each card interpretation must be 80–120 English words; overall_reading must be 150–200 English words."
        )

    @staticmethod
    def _user_prompt(question: str, cards: list[CardProviderInput]) -> str:
        card_payload = [
            {
                "card_id": str(card.card_id),
                "position": card.position.value,
                "card_title": card.card_title,
                "symbol_label": card.symbol_label,
                "tradition_name": card.tradition_name,
                "historical_evidence": card.historical_evidence,
                "approved_modern_editorial_content": card.editorial_content,
                "approved_symbol_interpretation": card.modern_interpretation,
            }
            for card in cards
        ]
        return json.dumps(
            {
                "question": question,
                "positions_in_required_order": [card.position.value for card in cards],
                "cards": card_payload,
            },
            ensure_ascii=False,
        )


__all__ = ["OpenAICompatibleReadingProvider", "ProviderOutputError"]
