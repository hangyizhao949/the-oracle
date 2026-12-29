"""Read-only oracle-card metadata endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.models.enums import PublicationStatus
from app.schemas.common import Page
from app.schemas.oracle_card import OracleCardDetail, OracleCardSummary
from app.services.oracle_cards import get_oracle_card, list_oracle_cards

router = APIRouter(prefix="/oracle-cards", tags=["oracle-cards"])
SessionDependency = Annotated[Session, Depends(get_session)]


@router.get("", response_model=Page[OracleCardSummary])
def read_oracle_cards(
    session: SessionDependency,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> Page[OracleCardSummary]:
    if status is not None and publication_status is not None and status is not publication_status:
        raise HTTPException(status_code=422, detail="status and publication_status must match")
    return list_oracle_cards(
        session,
        page=page,
        page_size=page_size,
        publication_status=status or publication_status,
    )


@router.get("/{identifier}", response_model=OracleCardDetail)
def read_oracle_card(
    identifier: str,
    session: SessionDependency,
    status: PublicationStatus | None = None,
    publication_status: PublicationStatus | None = None,
) -> OracleCardDetail:
    if status is not None and publication_status is not None and status is not publication_status:
        raise HTTPException(status_code=422, detail="status and publication_status must match")
    card = get_oracle_card(
        session,
        identifier,
        publication_status=status or publication_status,
    )
    if card is None:
        raise HTTPException(status_code=404, detail="Oracle card not found")
    return card
