"""Tests for canonical model enum values."""

import json

import pytest

from app.models.enums import (
    CardRole,
    DimensionRelevance,
    HistoricalNameType,
    PublicationStatus,
    RelationshipType,
    ReviewStatus,
    SourceType,
    SpreadPosition,
)


def test_publication_status_values() -> None:
    assert {status.value for status in PublicationStatus} == {
        "draft",
        "published",
        "archived",
    }


def test_review_status_values() -> None:
    assert {status.value for status in ReviewStatus} == {
        "unreviewed",
        "needs_review",
        "reviewed",
        "rejected",
    }


def test_source_type_values() -> None:
    assert {source_type.value for source_type in SourceType} == {
        "primary",
        "translation",
        "scholarly",
        "reference",
        "modern_interpretation",
    }


def test_historical_name_type_values() -> None:
    assert {name_type.value for name_type in HistoricalNameType} == {
        "historically_attested",
        "modern_reconstruction",
        "uncertain",
        "not_applicable",
    }


def test_relationship_type_values() -> None:
    assert {relationship.value for relationship in RelationshipType} == {
        "thematic_complement",
        "thematic_contrast",
        "shared_dimension",
        "historical_connection",
        "not_equivalent",
    }


def test_card_role_values() -> None:
    assert {role.value for role in CardRole} == {"primary", "supporting"}


def test_dimension_relevance_values() -> None:
    assert {relevance.value for relevance in DimensionRelevance} == {
        "primary",
        "secondary",
        "contextual",
    }


def test_spread_position_values() -> None:
    assert {position.value for position in SpreadPosition} == {"root", "veil", "way"}


@pytest.mark.parametrize(
    ("enum_type", "member_value"),
    [
        (PublicationStatus, "draft"),
        (ReviewStatus, "unreviewed"),
        (SourceType, "primary"),
        (HistoricalNameType, "historically_attested"),
        (RelationshipType, "thematic_complement"),
        (CardRole, "primary"),
        (DimensionRelevance, "primary"),
        (SpreadPosition, "root"),
    ],
)
def test_enum_members_behave_as_strings(enum_type: type, member_value: str) -> None:
    member = enum_type(member_value)

    assert isinstance(member, str)
    assert member == member_value
    assert json.dumps(member) == json.dumps(member_value)
