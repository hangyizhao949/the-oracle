"""Reading creation and immutable snapshot retrieval endpoints."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.db.session import get_session
from app.providers.mock import MockReadingProvider
from app.providers.openai_compatible import OpenAICompatibleReadingProvider
from app.schemas.readings import ReadingCreateRequest, ReadingResponse
from app.services.reading_engine import (
    InsufficientEligibleCards,
    InvalidTraditionSelection,
    ProviderGenerationError,
    ReadingEngine,
    reading_response,
)

router = APIRouter(prefix="/readings", tags=["readings"])
SessionDependency = Annotated[Session, Depends(get_session)]


def _engine() -> ReadingEngine:
    settings = Settings()
    if settings.reading_provider == "mock":
        return ReadingEngine(MockReadingProvider())
    if not settings.llm_api_key:
        raise ProviderGenerationError("reading provider is not configured")
    return ReadingEngine(
        OpenAICompatibleReadingProvider(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            timeout_seconds=settings.llm_timeout_seconds,
            max_tokens=settings.llm_max_tokens,
            prompt_version=settings.reading_prompt_version,
        )
    )


def _handle_engine_error(error: Exception) -> HTTPException:
    if isinstance(error, InvalidTraditionSelection):
        return HTTPException(status_code=422, detail=str(error))
    if isinstance(error, InsufficientEligibleCards):
        return HTTPException(status_code=409, detail=str(error))
    if isinstance(error, ProviderGenerationError):
        return HTTPException(status_code=503, detail=str(error))
    return HTTPException(status_code=500, detail="reading generation failed")


@router.post("", response_model=ReadingResponse, status_code=201)
def create_reading(request: ReadingCreateRequest, session: SessionDependency) -> ReadingResponse:
    try:
        reading = _engine().create(session, request)
    except (InvalidTraditionSelection, InsufficientEligibleCards, ProviderGenerationError) as error:
        session.rollback()
        raise _handle_engine_error(error) from error
    loaded = _engine().load(session, reading.id)
    assert loaded is not None
    return reading_response(loaded)


@router.get("/{reading_id}", response_model=ReadingResponse)
def get_reading(reading_id: UUID, session: SessionDependency) -> ReadingResponse:
    reading = _engine().load(session, reading_id)
    if reading is None:
        raise HTTPException(status_code=404, detail="Reading not found")
    return reading_response(reading)


@router.post("/{reading_id}/draw-again", response_model=ReadingResponse, status_code=201)
def draw_again(reading_id: UUID, session: SessionDependency) -> ReadingResponse:
    try:
        reading = _engine().draw_again(session, reading_id)
    except KeyError as error:
        session.rollback()
        raise HTTPException(status_code=404, detail="Reading not found") from error
    except (InvalidTraditionSelection, InsufficientEligibleCards, ProviderGenerationError) as error:
        session.rollback()
        raise _handle_engine_error(error) from error
    loaded = _engine().load(session, reading.id)
    assert loaded is not None
    return reading_response(loaded)
