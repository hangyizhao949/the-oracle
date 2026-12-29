"""Optional OpenAI-compatible recommendation provider for Talisman Studio."""

from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from app.schemas.talisman import TalismanModelOutput
from app.services.talisman_recommendations import RECIPE_CATALOG, detect_language, validate_recommendation


class ProviderRecommendationError(ValueError):
    """The provider response was unavailable or outside the allowlist."""


logger = logging.getLogger(__name__)


def _decode_json_object(content: str) -> dict[str, object]:
    """Decode a JSON object while tolerating common provider presentation wrappers.

    DeepSeek and other OpenAI-compatible endpoints may wrap an otherwise valid
    object in a Markdown code fence or append a short explanation. The extracted
    substring is still validated strictly by Pydantic immediately afterwards.
    """
    candidate = content.strip()
    if candidate.startswith("```"):
        candidate = candidate.split("\n", 1)[1] if "\n" in candidate else candidate[3:]
        if candidate.rstrip().endswith("```"):
            candidate = candidate.rstrip()[:-3].rstrip()
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start < 0 or end < start:
        raise json.JSONDecodeError("provider did not return a JSON object", candidate, 0)
    parsed = json.loads(candidate[start : end + 1])
    if not isinstance(parsed, dict):
        raise json.JSONDecodeError("provider JSON root is not an object", candidate, 0)
    return parsed


class OpenAICompatibleRecommendationProvider:
    name = "openai_compatible"

    def __init__(self, *, api_key: str, base_url: str, model: str, timeout_seconds: float, max_tokens: int, client: Any | None = None) -> None:
        self.model = model
        self.max_tokens = max_tokens
        self.base_url = base_url.rstrip("/")
        self.client = client or OpenAI(api_key=api_key, base_url=base_url, timeout=timeout_seconds, max_retries=0)

    def generate(self, intention: str):
        logger.info("talisman provider request started: provider=%s model=%s", self.name, self.model)
        language = detect_language(intention)
        language_instruction = {
            "zh": "The intention is Simplified Chinese. Write every generated guidance field in natural Simplified Chinese only. Keep only the supplied classical quotation in its original Chinese characters.",
            "en": "The intention is English. Write every generated guidance field in clear English. Preserve the supplied classical quotation only as a separate canonical field.",
            "mixed": "The intention mixes languages. Match the dominant language of each phrase without inventing translations, and keep the supplied classical quotation separate.",
        }[language]
        try:
            request_kwargs: dict[str, object] = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": (
                        "You provide one reflective cultural guidance object, not a prediction or diagnosis. "
                        "Identify the specific concern in the intention and distinguish the immediate situation from the underlying wish without inventing facts or merely repeating the intention verbatim. "
                        "Explain why the selected hexagram is relevant to that situation, connect the cultural meaning to the supplied motif guidance, and explain the suggested personal inscription. "
                        f"{language_instruction} "
                        "Choose exactly one recipe and its two compatible composition IDs from the allowlist. "
                        "Connect only the supplied historical layer to the modern editorial interpretation. "
                        "Do not invent or alter quotations, sources, line structures, cultural history, or IDs. Never call a classical quotation an original inscription. "
                        "The suggested_inscription must be concise original writing, never an ancient quotation. "
                        "Return one JSON object only, without Markdown fences or commentary, using exactly the requested schema."
                    )},
                    {"role": "user", "content": json.dumps({
                        "intention": intention,
                        "required_schema_version": "talisman-guidance-v1",
                        "required_fields": [
                            "schema_version", "recipe_id", "composition_ids", "language",
                            "intention_understanding", "recommendation_reason", "cultural_connection",
                            "motif_guidance", "suggested_inscription", "inscription_meaning",
                        ],
                        "allowed_recipes": list(_allowed_payload()),
                    }, ensure_ascii=False)},
                ],
                "max_tokens": self.max_tokens,
            }
            # DeepSeek and OpenAI both expose JSON mode. Other compatible
            # endpoints may not, so keep the capability check narrow and rely
            # on local parsing/validation everywhere else.
            if any(host in self.base_url.lower() for host in ("api.deepseek.com", "api.openai.com")):
                request_kwargs["response_format"] = {"type": "json_object"}
            response = self.client.chat.completions.create(**request_kwargs)
            content = response.choices[0].message.content
            if not content:
                raise ProviderRecommendationError("provider returned empty content")
            result = validate_recommendation(TalismanModelOutput.model_validate(_decode_json_object(content)), intention=intention)
            logger.info("talisman provider response validated: provider=%s recipe_id=%s", self.name, result.recipe_id)
            return result
        except ProviderRecommendationError:
            logger.warning("talisman provider response rejected: provider=%s stage=allowlist_or_empty", self.name)
            raise
        except json.JSONDecodeError as exc:
            logger.warning("talisman provider response rejected: provider=%s stage=json_parse error=%s", self.name, type(exc).__name__)
            raise ProviderRecommendationError("provider returned invalid JSON") from exc
        except (IndexError, KeyError, TypeError, ValidationError, ValueError) as exc:
            logger.warning("talisman provider response rejected: provider=%s stage=validation error=%s", self.name, type(exc).__name__)
            raise ProviderRecommendationError("provider returned invalid recommendation") from exc
        except Exception as exc:
            logger.warning("talisman provider request failed: provider=%s stage=network error=%s", self.name, type(exc).__name__)
            raise ProviderRecommendationError("provider request failed") from exc


def _allowed_payload() -> list[dict[str, object]]:
    return [
        {
            "recipe_id": recipe.recipe_id,
            "composition_ids": list(recipe.composition_ids),
            "label": recipe.label,
            "symbol": recipe.symbol,
            "hexagram_number": recipe.hexagram_number,
            "line_structure": list(recipe.line_structure),
            "classical_quotation": recipe.classical_quotation,
            "source_attribution": recipe.source_attribution,
            "modern_interpretation": recipe.modern_interpretation,
            "motif_guidance": recipe.motif_guidance,
            "personal_inscription_seed": recipe.suggested_inscription,
            "review_status": recipe.review_status,
        }
        for recipe in RECIPE_CATALOG.values()
    ]
