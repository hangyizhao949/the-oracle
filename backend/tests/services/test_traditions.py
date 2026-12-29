from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.enums import HistoricalNameType, PublicationStatus
from app.models.symbol import Symbol
from app.models.tradition import Tradition
from app.services.traditions import get_tradition


def _session() -> Session:
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda connection, _: connection.create_function("btrim", 1, str.strip))
    Base.metadata.create_all(engine)
    return Session(engine)


def _symbol(tradition: Tradition, slug: str, status: PublicationStatus) -> Symbol:
    return Symbol(
        tradition_id=tradition.id, slug=slug, canonical_name=slug, category="rune",
        historical_context="context", primary_source_meaning="meaning", misuse_constraints="safety",
        historical_name_status=HistoricalNameType.UNCERTAIN, publication_status=status,
    )


def test_tradition_detail_hides_children_without_visible_symbols() -> None:
    with _session() as session:
        parent = Tradition(code="parent", name="Parent")
        visible_child = Tradition(code="visible", name="Visible", parent_tradition=parent)
        draft_only_child = Tradition(code="draft-only", name="Draft only", parent_tradition=parent)
        session.add_all([parent, visible_child, draft_only_child])
        session.flush()
        session.add_all([
            _symbol(parent, "root", PublicationStatus.PUBLISHED),
            _symbol(visible_child, "child", PublicationStatus.PUBLISHED),
            _symbol(draft_only_child, "draft", PublicationStatus.DRAFT),
        ])
        session.commit()

        detail = get_tradition(session, "parent")
        assert detail is not None
        assert [child.code for child in detail.child_traditions] == ["visible"]


def test_tradition_detail_checks_child_visibility_in_one_batch() -> None:
    with _session() as session:
        parent = Tradition(code="parent", name="Parent")
        children = [
            Tradition(code=f"child-{index}", name=f"Child {index}", parent_tradition=parent)
            for index in range(3)
        ]
        session.add_all([parent, *children])
        session.flush()
        session.add(_symbol(parent, "root", PublicationStatus.PUBLISHED))
        session.add_all([
            _symbol(children[0], "visible-a", PublicationStatus.PUBLISHED),
            _symbol(children[1], "visible-b", PublicationStatus.PUBLISHED),
        ])
        session.commit()

        statements: list[str] = []
        from sqlalchemy import event

        def capture(*_args: object) -> None:
            statements.append(str(_args[2]))

        event.listen(session.bind, "before_cursor_execute", capture)
        detail = get_tradition(session, "parent")
        event.remove(session.bind, "before_cursor_execute", capture)

        assert detail is not None
        assert {child.code for child in detail.child_traditions} == {"child-0", "child-1"}
        # Parent visibility, parent lookup, child eager-load, and one batched
        # visibility query (rather than one query per child).
        assert len([sql for sql in statements if "SELECT" in sql.upper()]) == 4
