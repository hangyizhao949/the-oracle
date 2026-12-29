"""Mutation guards for reading records.

These guards are the application boundary. Database triggers are retained as a
defense-in-depth boundary for bulk jobs, admin SQL, and any future writer that
does not use these services.
"""

from sqlalchemy.orm import Session

from app.models.enums import ReadingStatus
from app.models.reading import Reading, ReadingCardDraw


def ensure_reading_mutable(reading: Reading) -> None:
    if ReadingStatus(reading.status) is ReadingStatus.COMPLETED:
        raise ValueError("completed reading is immutable")


def ensure_draw_mutable(draw: ReadingCardDraw, session: Session | None = None) -> None:
    if ReadingStatus(draw.status) is ReadingStatus.COMPLETED:
        raise ValueError("completed draw is immutable")
    parent = draw.reading
    if parent is None and session is not None:
        parent = session.get(Reading, draw.reading_id)
    if parent is None:
        raise ValueError("parent reading must be loaded before mutating a draw")
    if parent is not None and ReadingStatus(parent.status) is ReadingStatus.COMPLETED:
        raise ValueError("completed reading is immutable")
