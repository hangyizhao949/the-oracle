"""Create version-pinned readings and immutable card-draw snapshots.

Revision ID: 0005_readings
Revises: 0004_cards
Create Date: 2026-11-18
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0005_readings"
down_revision: str | None = "0004_cards"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


reading_status = postgresql.ENUM("in_progress", "completed", name="reading_status", create_type=False)


def upgrade() -> None:
    bind = op.get_bind()
    reading_status.create(bind, checkfirst=False)

    op.create_table(
        "readings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("knowledge_version", sa.String(length=100), nullable=False),
        sa.Column("prompt_version", sa.String(length=100), nullable=True),
        sa.Column("model_version", sa.String(length=100), nullable=True),
        sa.Column("status", reading_status, server_default=sa.text("'in_progress'"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "knowledge_version IN ('knowledge-v1')",
            name="ck_readings_knowledge_version_supported",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_readings_status", "readings", ["status"], unique=False)

    op.create_table(
        "reading_card_draws",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reading_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("card_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("draw_order", sa.Integer(), nullable=False),
        sa.Column("spread_position_code", sa.String(length=13), nullable=False),
        sa.Column("status", reading_status, server_default=sa.text("'in_progress'"), nullable=False),
        sa.Column("oracle_verse", sa.Text(), nullable=False),
        sa.Column("symbol_meaning", sa.Text(), nullable=False),
        sa.Column("personal_connection", sa.Text(), nullable=False),
        sa.Column("light", sa.Text(), nullable=False),
        sa.Column("shadow", sa.Text(), nullable=False),
        sa.Column("guidance", sa.Text(), nullable=False),
        sa.Column("reflection_question", sa.Text(), nullable=False),
        sa.Column("card_title_snapshot", sa.String(length=500), nullable=False),
        sa.Column("symbol_label_snapshot", sa.String(length=500), nullable=False),
        sa.Column("presentation_snapshot", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint(
            "spread_position_code IN ('root', 'veil', 'way')",
            name="ck_reading_card_draws_spread_position_code",
        ),
        sa.CheckConstraint("draw_order >= 0", name="ck_reading_card_draws_draw_order_nonnegative"),
        sa.ForeignKeyConstraint(["reading_id"], ["readings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["card_id"], ["oracle_cards.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reading_id", "draw_order", name="uq_reading_card_draws_reading_draw_order"),
    )
    op.create_index("ix_reading_card_draws_reading_id", "reading_card_draws", ["reading_id"], unique=False)
    op.create_index("ix_reading_card_draws_card_id", "reading_card_draws", ["card_id"], unique=False)
    op.create_index("ix_reading_card_draws_status", "reading_card_draws", ["status"], unique=False)

    # Services enforce this boundary for normal application writes. These
    # triggers cover direct SQL, bulk jobs, and future writers as well.
    op.execute(
        sa.text(
            """
            CREATE FUNCTION prevent_completed_reading_mutation()
            RETURNS trigger
            LANGUAGE plpgsql
            AS $$
                DECLARE
                    parent_status reading_status;
                BEGIN
                IF TG_TABLE_NAME = 'reading_card_draws' THEN
                    IF TG_OP IN ('DELETE', 'UPDATE') THEN
                        SELECT status INTO parent_status FROM readings WHERE id = OLD.reading_id;
                        IF parent_status = 'completed' THEN
                            RAISE EXCEPTION 'completed reading is immutable'
                                USING ERRCODE = 'check_violation';
                        END IF;
                    END IF;
                    IF TG_OP IN ('INSERT', 'UPDATE') THEN
                        SELECT status INTO parent_status FROM readings WHERE id = NEW.reading_id;
                        IF parent_status = 'completed' THEN
                            RAISE EXCEPTION 'completed reading is immutable'
                                USING ERRCODE = 'check_violation';
                        END IF;
                    END IF;
                END IF;
                IF TG_OP <> 'INSERT' THEN
                    IF OLD.status = 'completed' THEN
                        RAISE EXCEPTION 'completed % is immutable', TG_TABLE_NAME
                            USING ERRCODE = 'check_violation';
                    END IF;
                END IF;
                IF TG_OP = 'DELETE' THEN
                    RETURN OLD;
                END IF;
                RETURN NEW;
            END;
            $$
            """
        )
    )
    op.execute(
        sa.text(
            """
            CREATE TRIGGER readings_completed_immutable
            BEFORE UPDATE OR DELETE ON readings
            FOR EACH ROW EXECUTE FUNCTION prevent_completed_reading_mutation()
            """
        )
    )
    op.execute(
        sa.text(
            """
            CREATE TRIGGER reading_card_draws_completed_immutable
            BEFORE INSERT OR UPDATE OR DELETE ON reading_card_draws
            FOR EACH ROW EXECUTE FUNCTION prevent_completed_reading_mutation()
            """
        )
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER reading_card_draws_completed_immutable ON reading_card_draws")
    op.execute("DROP TRIGGER readings_completed_immutable ON readings")
    op.execute("DROP FUNCTION prevent_completed_reading_mutation()")
    op.drop_index("ix_reading_card_draws_status", table_name="reading_card_draws")
    op.drop_index("ix_reading_card_draws_card_id", table_name="reading_card_draws")
    op.drop_index("ix_reading_card_draws_reading_id", table_name="reading_card_draws")
    op.drop_table("reading_card_draws")
    op.drop_index("ix_readings_status", table_name="readings")
    op.drop_table("readings")
    bind = op.get_bind()
    reading_status.drop(bind, checkfirst=False)
