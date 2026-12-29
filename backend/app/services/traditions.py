"""Public query services for traditions."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import PublicationStatus
from app.models.symbol import Symbol
from app.models.tradition import Tradition
from app.schemas.common import Page, PageParams
from app.schemas.tradition import TraditionDetail, TraditionSummary
from app.services._query import paginate


def _summary(row: Tradition) -> TraditionSummary:
    return TraditionSummary.model_validate(row)


def list_traditions(
    session: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    publication_status: PublicationStatus | str | None = None,
) -> Page[TraditionSummary]:
    # Traditions do not have lifecycle columns; a public tradition is one with
    # at least one public symbol unless an explicit status asks for all taxonomy.
    status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    statement = (
        select(Tradition)
        .join(Symbol, Symbol.tradition_id == Tradition.id)
        .where(Symbol.publication_status == status)
        .order_by(Tradition.name)
        .distinct()
    )
    return paginate(session, statement, PageParams(page=page, page_size=page_size), _summary)


def get_tradition(
    session: Session,
    identifier: UUID | str,
    *,
    publication_status: PublicationStatus | str | None = None,
) -> TraditionDetail | None:
    statement = select(Tradition).options(selectinload(Tradition.child_traditions))
    try:
        identifier_uuid = UUID(str(identifier))
        statement = statement.where(Tradition.id == identifier_uuid)
    except ValueError:
        statement = statement.where(Tradition.code == str(identifier))
    tradition = session.scalar(statement)
    if tradition is None:
        return None
    visible_status = PublicationStatus(publication_status) if publication_status is not None else PublicationStatus.PUBLISHED
    has_visible = session.scalar(select(Symbol.id).where(Symbol.tradition_id == tradition.id, Symbol.publication_status == visible_status).limit(1))
    if has_visible is None:
        return None
    child_ids = [child.id for child in tradition.child_traditions]
    visible_child_ids = set(
        session.scalars(
            select(Symbol.tradition_id)
            .where(
                Symbol.tradition_id.in_(child_ids),
                Symbol.publication_status == visible_status,
            )
            .distinct()
        ).all()
    ) if child_ids else set()
    visible_children = [child for child in tradition.child_traditions if child.id in visible_child_ids]
    return TraditionDetail.model_validate({
        "id": tradition.id,
        "code": tradition.code,
        "name": tradition.name,
        "description": tradition.description,
        "parent_tradition_id": tradition.parent_tradition_id,
        "child_traditions": visible_children,
    })
