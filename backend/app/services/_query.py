"""Small shared helpers for SQLAlchemy-backed query services."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.enums import PublicationStatus
from app.schemas.common import Page, PageParams

T = TypeVar("T")


def lifecycle_filter(column: Any, publication_status: Any) -> Any:
    """Apply public-by-default lifecycle filtering; explicit filters are honored."""
    return column == (publication_status or PublicationStatus.PUBLISHED)


def paginate(session: Session, statement: Select[Any], params: PageParams, mapper: Callable[[Any], T]) -> Page[T]:
    total = session.scalar(select(func.count()).select_from(statement.order_by(None).subquery())) or 0
    rows = session.scalars(
        statement.offset((params.page - 1) * params.page_size).limit(params.page_size)
    ).all()
    return Page(items=[mapper(row) for row in rows], page=params.page, page_size=params.page_size, total=total)
