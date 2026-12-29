"""Create core tradition, source, and symbol knowledge tables.

Revision ID: 0002_core_knowledge
Revises: 0001_baseline
Create Date: 2026-11-17
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "0002_core_knowledge"
down_revision: str | None = "0001_baseline"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


source_type = postgresql.ENUM(
    "primary",
    "translation",
    "scholarly",
    "reference",
    "modern_interpretation",
    name="source_type",
    create_type=False,
)
review_status = postgresql.ENUM(
    "unreviewed", "needs_review", "reviewed", "rejected", name="review_status", create_type=False
)
publication_status = postgresql.ENUM(
    "draft", "published", "archived", name="publication_status", create_type=False
)
historical_name_type = postgresql.ENUM(
    "historically_attested",
    "modern_reconstruction",
    "uncertain",
    "not_applicable",
    name="historical_name_type",
    create_type=False,
)


def upgrade() -> None:
    """Create the core knowledge schema without changing the baseline revision."""
    bind = op.get_bind()
    source_type.create(bind, checkfirst=False)
    review_status.create(bind, checkfirst=False)
    publication_status.create(bind, checkfirst=False)
    historical_name_type.create(bind, checkfirst=False)

    op.create_table(
        "traditions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("parent_tradition_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.CheckConstraint("btrim(code) <> ''", name="ck_traditions_code_not_blank"),
        sa.ForeignKeyConstraint(
            ["parent_tradition_id"], ["traditions.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_traditions_code"),
    )
    op.create_index(
        "ix_traditions_parent_tradition_id", "traditions", ["parent_tradition_id"], unique=False
    )

    op.create_table(
        "sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("citation_key", sa.String(length=255), nullable=False),
        sa.Column("source_type", source_type, nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("author", sa.String(length=500), nullable=True),
        sa.Column("publisher", sa.String(length=500), nullable=True),
        sa.Column("publication_year", sa.Integer(), nullable=True),
        sa.Column("source_url", sa.String(length=2048), nullable=True),
        sa.Column("language_code", sa.String(length=16), nullable=True),
        sa.Column("original_title", sa.Text(), nullable=True),
        sa.Column("translator_or_editor", sa.String(length=500), nullable=True),
        sa.Column("claim_supported", sa.Text(), nullable=False),
        sa.Column(
            "evidence_review_status",
            review_status,
            server_default=sa.text("'unreviewed'"),
            nullable=False,
        ),
        sa.Column(
            "publication_status",
            publication_status,
            server_default=sa.text("'draft'"),
            nullable=False,
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("citation_key", name="uq_sources_citation_key"),
    )
    op.create_index("ix_sources_source_type", "sources", ["source_type"], unique=False)
    op.create_index(
        "ix_sources_evidence_review_status", "sources", ["evidence_review_status"], unique=False
    )
    op.create_index(
        "ix_sources_publication_status", "sources", ["publication_status"], unique=False
    )

    op.create_table(
        "symbols",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tradition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("canonical_name", sa.String(length=500), nullable=False),
        sa.Column("category", sa.String(length=255), nullable=False),
        sa.Column("historical_context", sa.Text(), nullable=False),
        sa.Column("primary_source_meaning", sa.Text(), nullable=False),
        sa.Column("misuse_constraints", sa.Text(), nullable=False),
        sa.Column("historical_name_status", historical_name_type, nullable=False),
        sa.Column("original_name", sa.String(length=500), nullable=True),
        sa.Column("original_language_code", sa.String(length=16), nullable=True),
        sa.Column("translated_name", sa.String(length=500), nullable=True),
        sa.Column("translation_language_code", sa.String(length=16), nullable=True),
        sa.Column("translation_notes", sa.Text(), nullable=True),
        sa.Column("modern_name", sa.String(length=500), nullable=True),
        sa.Column("modern_interpretation", sa.Text(), nullable=True),
        sa.Column("modern_usage_notes", sa.Text(), nullable=True),
        sa.Column("relevant_themes", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("visual_motifs", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("confidence", sa.Numeric(precision=3, scale=2), nullable=True),
        sa.Column(
            "historical_evidence_review_status",
            review_status,
            server_default=sa.text("'unreviewed'"),
            nullable=False,
        ),
        sa.Column(
            "modern_interpretation_review_status",
            review_status,
            server_default=sa.text("'unreviewed'"),
            nullable=False,
        ),
        sa.Column(
            "publication_status",
            publication_status,
            server_default=sa.text("'draft'"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.CheckConstraint(
            "confidence >= 0 AND confidence <= 1", name="ck_symbols_confidence_range"
        ),
        sa.ForeignKeyConstraint(["tradition_id"], ["traditions.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tradition_id", "slug", name="uq_symbols_tradition_slug"),
    )
    op.create_index("ix_symbols_tradition_id", "symbols", ["tradition_id"], unique=False)
    op.create_index("ix_symbols_category", "symbols", ["category"], unique=False)
    op.create_index(
        "ix_symbols_historical_evidence_review_status",
        "symbols",
        ["historical_evidence_review_status"],
        unique=False,
    )
    op.create_index(
        "ix_symbols_modern_interpretation_review_status",
        "symbols",
        ["modern_interpretation_review_status"],
        unique=False,
    )
    op.create_index(
        "ix_symbols_publication_status", "symbols", ["publication_status"], unique=False
    )


def downgrade() -> None:
    """Remove core knowledge tables and their enum types."""
    op.drop_index("ix_symbols_publication_status", table_name="symbols")
    op.drop_index("ix_symbols_modern_interpretation_review_status", table_name="symbols")
    op.drop_index("ix_symbols_historical_evidence_review_status", table_name="symbols")
    op.drop_index("ix_symbols_category", table_name="symbols")
    op.drop_index("ix_symbols_tradition_id", table_name="symbols")
    op.drop_table("symbols")
    op.drop_index("ix_sources_publication_status", table_name="sources")
    op.drop_index("ix_sources_evidence_review_status", table_name="sources")
    op.drop_index("ix_sources_source_type", table_name="sources")
    op.drop_table("sources")
    op.drop_index("ix_traditions_parent_tradition_id", table_name="traditions")
    op.drop_table("traditions")

    bind = op.get_bind()
    historical_name_type.drop(bind, checkfirst=False)
    publication_status.drop(bind, checkfirst=False)
    review_status.drop(bind, checkfirst=False)
    source_type.drop(bind, checkfirst=False)
