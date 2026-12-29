"""Contract tests for the tradition model."""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import CheckConstraint, inspect
from sqlalchemy.dialects.postgresql import UUID

from app.models.tradition import Tradition


def test_tradition_uses_uuid_identity_and_optional_self_parent() -> None:
    mapper = inspect(Tradition)
    id_column = mapper.columns.id
    parent_column = mapper.columns.parent_tradition_id

    assert isinstance(id_column.type, UUID)
    assert id_column.primary_key
    assert isinstance(parent_column.type, UUID)
    assert parent_column.nullable
    assert next(iter(parent_column.foreign_keys)).target_fullname == "traditions.id"


def test_tradition_timestamps_have_datetime_annotations() -> None:
    annotations = Tradition.__annotations__

    assert annotations["created_at"] == "Mapped[datetime]"
    assert annotations["updated_at"] == "Mapped[datetime]"


def test_tradition_code_is_unique_and_must_not_be_blank() -> None:
    table = Tradition.__table__

    assert any(
        constraint.name == "uq_traditions_code" for constraint in table.constraints
    )
    assert any(
        isinstance(constraint, CheckConstraint) and "btrim(code) <> ''" in str(constraint.sqltext)
        for constraint in table.constraints
    )


def test_tradition_rejects_itself_as_parent() -> None:
    tradition_id = uuid.uuid4()
    tradition = Tradition(id=tradition_id, code="hermeticism", name="Hermeticism")

    with pytest.raises(ValueError, match="cannot be its own parent"):
        tradition.parent_tradition_id = tradition_id

    with pytest.raises(ValueError, match="cannot be its own parent"):
        tradition.parent_tradition = tradition
