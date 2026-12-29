"""Create oracle card identities and card-symbol associations.

Revision ID: 0004_cards
Revises: 0003_relationships
Create Date: 2026-11-18
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0004_cards"
down_revision: str | None = "0003_relationships"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


card_role = postgresql.ENUM("primary", "supporting", name="card_role", create_type=False)
publication_status = postgresql.ENUM(
    "draft", "published", "archived", name="publication_status", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    card_role.create(bind, checkfirst=False)

    op.create_table(
        "oracle_cards",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("subtitle", sa.String(length=500), nullable=True),
        sa.Column("artwork_brief", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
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
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_oracle_cards_slug"),
    )
    op.create_index(
        "ix_oracle_cards_publication_status", "oracle_cards", ["publication_status"], unique=False
    )

    op.create_table(
        "card_symbols",
        sa.Column("card_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("symbol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", card_role, nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "display_order >= 0", name="ck_card_symbols_display_order_nonnegative"
        ),
        sa.ForeignKeyConstraint(["card_id"], ["oracle_cards.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["symbol_id"], ["symbols.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("card_id", "symbol_id"),
        sa.UniqueConstraint("card_id", "display_order", name="uq_card_symbols_display_order"),
    )
    op.create_index(
        "uq_card_symbols_one_primary",
        "card_symbols",
        ["card_id"],
        unique=True,
        postgresql_where=sa.text("role = 'primary'"),
    )


def downgrade() -> None:
    op.drop_index("uq_card_symbols_one_primary", table_name="card_symbols")
    op.drop_table("card_symbols")
    op.drop_index("ix_oracle_cards_publication_status", table_name="oracle_cards")
    op.drop_table("oracle_cards")

    bind = op.get_bind()
    card_role.drop(bind, checkfirst=False)
