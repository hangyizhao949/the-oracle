from __future__ import annotations

import uuid

import pytest
from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Index, PrimaryKeyConstraint, UniqueConstraint, inspect
from sqlalchemy.dialects.postgresql import UUID

from app.models.enums import CardRole, PublicationStatus
from app.models.oracle_card import OracleCard, CardSymbol


def _column(model: type, name: str):
    return inspect(model).columns[name]


def test_oracle_card_contains_fixed_identity_metadata_and_lifecycle_fields_only() -> None:
    table = OracleCard.__table__
    assert isinstance(_column(OracleCard, "id").type, UUID)
    assert not _column(OracleCard, "slug").nullable
    assert not _column(OracleCard, "name").nullable
    for field in ("subtitle", "artwork_brief", "description", "interpretation_content"):
        assert _column(OracleCard, field).nullable
    assert _column(OracleCard, "publication_status").type.enum_class is PublicationStatus
    assert {column.name for column in table.columns} == {
        "id", "slug", "name", "subtitle", "artwork_brief", "description", "interpretation_content",
        "publication_status", "created_at", "updated_at", "version",
    }
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_oracle_cards_slug"
        for constraint in table.constraints
    )


def test_oracle_card_has_no_verse_field() -> None:
    assert "oracle_verse" not in OracleCard.__table__.columns


def test_card_symbol_is_composite_association_with_role_and_order_constraints() -> None:
    table = CardSymbol.__table__
    pk = next(c for c in table.constraints if isinstance(c, PrimaryKeyConstraint))
    assert {column.name for column in pk.columns} == {"card_id", "symbol_id"}
    assert _column(CardSymbol, "role").type.enum_class is CardRole
    assert not _column(CardSymbol, "display_order").nullable
    assert {fk.target_fullname for fk in table.foreign_keys} == {"oracle_cards.id", "symbols.id"}
    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "ck_card_symbols_display_order_nonnegative"
        for constraint in table.constraints
    )
    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_card_symbols_display_order"
        for constraint in table.constraints
    )


def test_card_symbol_has_partial_unique_primary_index() -> None:
    indexes = [index for index in CardSymbol.__table__.indexes if isinstance(index, Index)]
    primary_index = next(index for index in indexes if index.name == "uq_card_symbols_one_primary")
    assert primary_index.unique is True
    assert str(primary_index.dialect_options["postgresql"]["where"]) == "role = 'primary'"


def test_card_relationships_use_cascade_foreign_keys_and_passive_deletes() -> None:
    assert inspect(OracleCard).relationships.card_symbols.passive_deletes is True
    assert inspect(CardSymbol).relationships.card.passive_deletes is True
    assert inspect(CardSymbol).relationships.symbol.passive_deletes is True
    for foreign_key in CardSymbol.__table__.foreign_keys:
        assert foreign_key.ondelete == "CASCADE"


def test_oracle_card_rejects_more_than_two_supporting_symbols() -> None:
    card = OracleCard(
        slug="the-sun",
        name="The Sun",
        card_symbols=[
            CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.SUPPORTING, display_order=1),
            CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.SUPPORTING, display_order=2),
        ],
    )
    with pytest.raises(ValueError, match="two supporting"):
        card.card_symbols.append(
            CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.SUPPORTING, display_order=3)
        )


def test_oracle_card_rejects_role_mutation_that_exceeds_supporting_limit() -> None:
    primary = CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.PRIMARY, display_order=0)
    card = OracleCard(
        slug="the-moon",
        name="The Moon",
        card_symbols=[
            primary,
            CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.SUPPORTING, display_order=1),
            CardSymbol(symbol_id=uuid.uuid4(), role=CardRole.SUPPORTING, display_order=2),
        ],
    )
    with pytest.raises(ValueError, match="two supporting"):
        primary.role = CardRole.SUPPORTING
