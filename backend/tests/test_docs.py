"""Contract tests for the repository documentation."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    path = REPOSITORY_ROOT / relative_path
    assert path.is_file(), f"missing documentation file: {relative_path}"
    return path.read_text(encoding="utf-8")


_DATABASE_URL_ASSIGNMENT = re.compile(
    r"(?im)^\s*(?:export\s+)?(?:DATABASE_URL|TEST_DATABASE_URL)\s*=\s*(?P<url>postgresql[^\s`]+)"
)
_PASSWORD_ASSIGNMENT = re.compile(
    r"(?im)^\s*(?:export\s+)?POSTGRES_PASSWORD\s*=\s*(?P<password>[^\s#`]+)"
)
_PLACEHOLDER_MARKERS = (
    "<",
    ">",
    "${",
    "changeme",
    "example",
    "local-password",
    "placeholder",
    "replace-with",
    "your-",
)


def _assert_no_real_looking_credentials(text: str) -> None:
    """Reject credentials in docs unless they are visibly placeholders."""
    for match in _DATABASE_URL_ASSIGNMENT.finditer(text):
        parsed = urlsplit(match.group("url"))
        password = unquote(parsed.password or "")
        assert password, "database URL examples must not omit an explicit placeholder password"
        assert any(marker in password.lower() for marker in _PLACEHOLDER_MARKERS), (
            "database URL contains a real-looking password; use a visibly fake placeholder"
        )
    for match in _PASSWORD_ASSIGNMENT.finditer(text):
        password = match.group("password")
        assert any(marker in password.lower() for marker in _PLACEHOLDER_MARKERS), (
            "POSTGRES_PASSWORD contains a real-looking secret; use a visibly fake placeholder"
        )


def test_required_documentation_files_exist() -> None:
    for path in (
        "README.md",
        "docs/architecture.md",
        "docs/knowledge-schema.md",
        "docs/api-specification.md",
        "docs/data-governance.md",
    ):
        _read(path)


def test_readme_documents_local_setup_and_development_commands() -> None:
    readme = _read("README.md")
    required_terms = (
        "postgres:16",
        "DATABASE_URL",
        "TEST_DATABASE_URL",
        "docker compose up -d postgres",
        "alembic upgrade head",
        "seed",
        "pytest",
        "uvicorn",
    )
    for term in required_terms:
        assert term in readme


def test_readme_and_docs_do_not_publish_real_looking_database_credentials() -> None:
    documentation = [_read("README.md")]
    documentation.extend(
        path.read_text(encoding="utf-8")
        for path in (REPOSITORY_ROOT / "docs").glob("*.md")
    )
    for text in documentation:
        _assert_no_real_looking_credentials(text)


def test_credential_scan_rejects_a_real_looking_password() -> None:
    with pytest.raises(AssertionError, match="real-looking"):
        _assert_no_real_looking_credentials(
            "DATABASE_URL=postgresql+psycopg://oracle:actual-production-secret@db/oracle"
        )


def test_schema_docs_cover_extensible_entities_without_schema_changes() -> None:
    schema = _read("docs/knowledge-schema.md")
    for term in (
        "traditions",
        "sources",
        "symbols",
        "interpretation_dimensions",
        "symbol_relationships",
        "oracle_cards",
        "without a schema change",
        "knowledge-v1",
    ):
        assert term in schema


def test_governance_docs_separate_evidence_and_interpretation() -> None:
    governance = _read("docs/data-governance.md")
    for term in (
        "historical evidence",
        "modern interpretation",
        "separate review",
        "draft",
        "published",
        "no fabricated references",
        "Reading",
        "immutable",
        "provenance",
    ):
        assert term in governance


def test_architecture_and_api_docs_describe_release_and_contracts() -> None:
    architecture = _read("docs/architecture.md")
    api = _read("docs/api-specification.md")
    for term in ("PostgreSQL 16", "Alembic", "seed", "Reading", "provenance"):
        assert term in architecture
    for term in ("/traditions", "/symbols", "/oracle-cards", "publication", "knowledge-v1"):
        assert term in api


def test_api_docs_match_current_response_and_visibility_contract() -> None:
    api = _read("docs/api-specification.md")
    for term in (
        "no authentication",
        "status",
        "publication_status",
        "historical_evidence",
        "modern_interpretation",
        "cultural_safety",
        "evidence source",
        "UUID or code",
        "UUID or slug",
        "does not include the association's `relationship_type`",
        "Card responses expose card metadata and symbol associations only",
        "do not retain source relationships or review state",
    ):
        assert term in api


def test_schema_and_governance_docs_do_not_overstate_lifecycle_fields() -> None:
    schema = _read("docs/knowledge-schema.md")
    governance = _read("docs/data-governance.md")
    assert "do not have review/publication columns" in schema
    assert "no publication-status field" in governance
    assert "interpretation dimensions" in schema
    assert "interpretation dimensions" in governance


def test_docs_pin_knowledge_v1_and_completed_reading_immutability() -> None:
    architecture = _read("docs/architecture.md")
    schema = _read("docs/knowledge-schema.md")
    governance = _read("docs/data-governance.md")
    api = _read("docs/api-specification.md")

    assert "knowledge_version" in architecture
    assert "knowledge-v1" in architecture
    assert "knowledge-v1" in schema
    assert "knowledge-v1" in api
    assert "knowledge-v1" in governance

    boundary = " ".join((schema, governance, architecture))
    for term in (
        "completed",
        "immutable",
        "application services",
        "database triggers",
        "direct SQL",
        "draw snapshots",
    ):
        assert term in boundary
