"""Talisman Studio recommendation route."""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import TalismanSettings
from app.providers.talisman_recommendation import OpenAICompatibleRecommendationProvider, ProviderRecommendationError
from app.schemas.talisman import TalismanRecommendation, TalismanRecommendationRequest
from app.services.talisman_recommendations import fallback_recommendation

router = APIRouter(prefix="/talisman", tags=["talisman"])
logger = logging.getLogger(__name__)


def recommend_intention(intention: str, settings: TalismanSettings | None = None) -> TalismanRecommendation:
    settings = settings or TalismanSettings()
    logger.info(
        "talisman recommendation configured: provider=%s model=%s key_configured=%s",
        settings.reading_provider,
        settings.llm_model,
        bool(settings.llm_api_key),
    )
    if settings.reading_provider == "openai_compatible" and settings.llm_api_key:
        try:
            return OpenAICompatibleRecommendationProvider(
                api_key=settings.llm_api_key,
                base_url=settings.llm_base_url,
                model=settings.llm_model,
                timeout_seconds=min(settings.llm_timeout_seconds, 12),
                max_tokens=min(settings.llm_max_tokens, 300),
            ).generate(intention)
        except ProviderRecommendationError as exc:
            logger.warning(
                "talisman provider stage failed: error=%s fallback=deterministic",
                type(exc).__name__,
            )
    elif settings.reading_provider == "openai_compatible":
        logger.warning("talisman provider stage skipped: missing_api_key")
    logger.info("talisman recommendation source=mock-fallback")
    return fallback_recommendation(intention)


@router.post("/recommend", response_model=TalismanRecommendation)
def recommend(request: TalismanRecommendationRequest) -> TalismanRecommendation:
    try:
        return recommend_intention(request.intention)
    except Exception as exc:
        logger.error("talisman recommendation route failed at configuration stage: %s", type(exc).__name__)
        raise HTTPException(status_code=503, detail="recommendation unavailable") from exc
