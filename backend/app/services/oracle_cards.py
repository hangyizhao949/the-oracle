"""Public query services for fixed oracle-card metadata."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import PublicationStatus
from app.models.oracle_card import OracleCard
from app.models.oracle_card import CardSymbol
from app.schemas.common import Page, PageParams
from app.schemas.oracle_card import CardSymbolResponse, OracleCardDetail, OracleCardSummary
from app.services._query import paginate


def _summary(card: OracleCard) -> OracleCardSummary:
    return OracleCardSummary.model_validate(card)


def list_oracle_cards(
    session: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    publication_status: PublicationStatus | str | None = None,
) -> Page[OracleCardSummary]:
    status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    statement = select(OracleCard).where(OracleCard.publication_status == status).order_by(OracleCard.name)
    return paginate(session, statement, PageParams(page=page, page_size=page_size), _summary)


def get_oracle_card(
    session: Session,
    identifier: UUID | str,
    *,
    publication_status: PublicationStatus | str | None = None,
) -> OracleCardDetail | None:
    status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    statement = select(OracleCard).options(selectinload(OracleCard.card_symbols).joinedload(CardSymbol.symbol)).where(OracleCard.publication_status == status)
    try:
        statement = statement.where(OracleCard.id == UUID(str(identifier)))
    except ValueError:
        statement = statement.where(OracleCard.slug == str(identifier))
    card = session.scalar(statement)
    if card is None:
        return None
    symbols = sorted(card.card_symbols, key=lambda association: association.display_order)
    return OracleCardDetail(
        id=card.id, slug=card.slug, name=card.name, subtitle=card.subtitle,
        artwork_brief=card.artwork_brief, description=card.description,
        publication_status=card.publication_status,
        symbols=[CardSymbolResponse(
            symbol_id=association.symbol.id,
            slug=association.symbol.slug,
            canonical_name=association.symbol.canonical_name,
            role=association.role,
            display_order=association.display_order,
        ) for association in symbols if association.symbol.publication_status == status],
    )
