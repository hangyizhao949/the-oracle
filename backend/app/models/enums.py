"""Canonical string enums used by database models."""

from enum import Enum


def enum_values(enum_type: type[Enum]) -> list[str]:
    """Return persisted enum labels from canonical string enum values."""
    return [member.value for member in enum_type]


class PublicationStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ReviewStatus(str, Enum):
    UNREVIEWED = "unreviewed"
    NEEDS_REVIEW = "needs_review"
    REVIEWED = "reviewed"
    REJECTED = "rejected"


class SourceType(str, Enum):
    PRIMARY = "primary"
    TRANSLATION = "translation"
    SCHOLARLY = "scholarly"
    REFERENCE = "reference"
    MODERN_INTERPRETATION = "modern_interpretation"


class HistoricalNameType(str, Enum):
    HISTORICALLY_ATTESTED = "historically_attested"
    MODERN_RECONSTRUCTION = "modern_reconstruction"
    UNCERTAIN = "uncertain"
    NOT_APPLICABLE = "not_applicable"


class RelationshipType(str, Enum):
    THEMATIC_COMPLEMENT = "thematic_complement"
    THEMATIC_CONTRAST = "thematic_contrast"
    SHARED_DIMENSION = "shared_dimension"
    HISTORICAL_CONNECTION = "historical_connection"
    NOT_EQUIVALENT = "not_equivalent"


class SourceRelationshipType(str, Enum):
    HISTORICAL_EVIDENCE = "historical_evidence"
    TRANSLATION_EVIDENCE = "translation_evidence"
    MODERN_INTERPRETATION = "modern_interpretation"
    CONTEXTUAL_REFERENCE = "contextual_reference"


# Descriptive alias retained for callers that refer to the association by table name.
SymbolSourceRelationshipType = SourceRelationshipType


class CardRole(str, Enum):
    PRIMARY = "primary"
    SUPPORTING = "supporting"


class DimensionRelevance(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    CONTEXTUAL = "contextual"


class SpreadPosition(str, Enum):
    ROOT = "root"
    VEIL = "veil"
    WAY = "way"


class ReadingStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class ReadingSelectionMode(str, Enum):
    ORACLE_DECIDE = "oracle_decide"
    CHOOSE_TRADITIONS = "choose_traditions"
