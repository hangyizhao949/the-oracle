"""Create interpretation dimensions and typed symbol relationships.

Revision ID: 0003_relationships
Revises: 0002_core_knowledge
Create Date: 2026-11-18
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0003_relationships"
down_revision: str | None = "0002_core_knowledge"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


dimension_relevance = postgresql.ENUM(
    "primary", "secondary", "contextual", name="dimension_relevance", create_type=False
)
symbol_source_relationship_type = postgresql.ENUM(
    "historical_evidence",
    "translation_evidence",
    "modern_interpretation",
    "contextual_reference",
    name="symbol_source_relationship_type",
    create_type=False,
)
relationship_type = postgresql.ENUM(
    "thematic_complement",
    "thematic_contrast",
    "shared_dimension",
    "historical_connection",
    "not_equivalent",
    name="relationship_type",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    dimension_relevance.create(bind, checkfirst=False)
    symbol_source_relationship_type.create(bind, checkfirst=False)
    relationship_type.create(bind, checkfirst=False)

    op.create_table(
        "interpretation_dimensions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_interpretation_dimensions_code"),
    )

    op.create_table(
        "symbol_dimensions",
        sa.Column("symbol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("dimension_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relevance", dimension_relevance, nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["symbol_id"], ["symbols.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["dimension_id"], ["interpretation_dimensions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("symbol_id", "dimension_id"),
    )

    op.create_table(
        "symbol_sources",
        sa.Column("symbol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relationship_type", symbol_source_relationship_type, nullable=False),
        sa.Column("association_notes", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["symbol_id"], ["symbols.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("symbol_id", "source_id"),
    )

    op.create_table(
        "symbol_relationships",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_symbol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_symbol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relationship_type", relationship_type, nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("evidence_source_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.CheckConstraint(
            "source_symbol_id <> target_symbol_id", name="ck_symbol_relationships_distinct_symbols"
        ),
        sa.CheckConstraint(
            "relationship_type <> 'historical_connection' OR evidence_source_id IS NOT NULL",
            name="ck_symbol_relationships_historical_evidence",
        ),
        sa.ForeignKeyConstraint(["source_symbol_id"], ["symbols.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["target_symbol_id"], ["symbols.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["evidence_source_id"], ["sources.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_symbol_id", "target_symbol_id", "relationship_type",
            name="uq_symbol_relationships_typed_relation",
        ),
    )
    op.create_index("ix_symbol_relationships_source_symbol_id", "symbol_relationships", ["source_symbol_id"])
    op.create_index("ix_symbol_relationships_target_symbol_id", "symbol_relationships", ["target_symbol_id"])
    op.create_index("ix_symbol_relationships_evidence_source_id", "symbol_relationships", ["evidence_source_id"])


def downgrade() -> None:
    op.drop_index("ix_symbol_relationships_evidence_source_id", table_name="symbol_relationships")
    op.drop_index("ix_symbol_relationships_target_symbol_id", table_name="symbol_relationships")
    op.drop_index("ix_symbol_relationships_source_symbol_id", table_name="symbol_relationships")
    op.drop_table("symbol_relationships")
    op.drop_table("symbol_sources")
    op.drop_table("symbol_dimensions")
    op.drop_table("interpretation_dimensions")

    bind = op.get_bind()
    relationship_type.drop(bind, checkfirst=False)
    symbol_source_relationship_type.drop(bind, checkfirst=False)
    dimension_relevance.drop(bind, checkfirst=False)
