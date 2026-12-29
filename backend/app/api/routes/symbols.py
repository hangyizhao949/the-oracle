"""Read-only symbol, source, and relationship endpoints."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.models.enums import HistoricalNameType, PublicationStatus, ReviewStatus
from app.schemas.common import Page, RelationshipResponse, SourceResponse
from app.schemas.symbol import SymbolDetail, SymbolSummary
from app.services.symbols import get_symbol, list_symbols

router = APIRouter(prefix="/symbols", tags=["symbols"])
SessionDependency = Annotated[Session, Depends(get_session)]


def _status(status: PublicationStatus | None, publication_status: PublicationStatus | None) -> PublicationStatus | None:
    if status is not None and publication_status is not None and status is not publication_status:
        raise HTTPException(status_code=422, detail="status and publication_status must match")
    return status or publication_status


def _detail(session: Session, identifier: str, status: PublicationStatus | None) -> SymbolDetail:
    symbol = get_symbol(session, identifier, publication_status=status)
    if symbol is None:
        raise HTTPException(status_code=404, detail="Symbol not found")
    return symbol


@router.get("", response_model=Page[SymbolSummary])
def read_symbols(
    session: SessionDependency,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    tradition: UUID | str | None = None,
    category: str | None = None,
    historical_name_status: HistoricalNameType | None = None,
    review: ReviewStatus | None = None,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> Page[SymbolSummary]:
    return list_symbols(
        session,
        page=page,
        page_size=page_size,
        tradition=tradition,
        category=category,
        historical_name_status=historical_name_status,
        review=review,
        publication_status=_status(status, publication_status),
    )


@router.get("/{identifier}/sources", response_model=list[SourceResponse])
def read_symbol_sources(
    identifier: str,
    session: SessionDependency,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> list[SourceResponse]:
    return _detail(session, identifier, _status(status, publication_status)).sources


@router.get("/{identifier}/relationships", response_model=list[RelationshipResponse])
def read_symbol_relationships(
    identifier: str,
    session: SessionDependency,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> list[RelationshipResponse]:
    return _detail(session, identifier, _status(status, publication_status)).relationships


@router.get("/{identifier}", response_model=SymbolDetail)
def read_symbol(
    identifier: str,
    session: SessionDependency,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> SymbolDetail:
    return _detail(session, identifier, _status(status, publication_status))
