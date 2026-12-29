"""Read-only tradition endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.models.enums import PublicationStatus
from app.schemas.common import Page
from app.schemas.tradition import TraditionDetail, TraditionSummary
from app.services.traditions import get_tradition, list_traditions

router = APIRouter(prefix="/traditions", tags=["traditions"])
SessionDependency = Annotated[Session, Depends(get_session)]


def _status(status: PublicationStatus | None, publication_status: PublicationStatus | None) -> PublicationStatus | None:
    if status is not None and publication_status is not None and status is not publication_status:
        raise HTTPException(status_code=422, detail="status and publication_status must match")
    return status or publication_status


@router.get("", response_model=Page[TraditionSummary])
def read_traditions(
    session: SessionDependency,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> Page[TraditionSummary]:
    return list_traditions(session, page=page, page_size=page_size, publication_status=_status(status, publication_status))


@router.get("/{identifier}", response_model=TraditionDetail)
def read_tradition(
    identifier: str,
    session: SessionDependency,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> TraditionDetail:
    tradition = get_tradition(session, identifier, publication_status=_status(status, publication_status))
    if tradition is None:
        raise HTTPException(status_code=404, detail="Tradition not found")
    return tradition
