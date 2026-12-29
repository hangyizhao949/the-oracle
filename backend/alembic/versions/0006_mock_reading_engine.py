"""Add Phase 2A reading requests, tradition selections, and provider snapshots."""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0006_mock_reading_engine"
down_revision: str | None = "0005_readings"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


reading_selection_mode = postgresql.ENUM(
    "oracle_decide", "choose_traditions", name="reading_selection_mode", create_type=False
)
card_role = postgresql.ENUM("primary", "supporting", name="card_role", create_type=False)


def upgrade() -> None:
    bind = op.get_bind()
    reading_selection_mode.create(bind, checkfirst=False)

    op.add_column("readings", sa.Column("question", sa.Text(), nullable=True))
    op.add_column("readings", sa.Column("selection_mode", reading_selection_mode, nullable=True))
    op.add_column("readings", sa.Column("provider_name", sa.String(length=100), nullable=True))
    op.add_column("readings", sa.Column("provider_version", sa.String(length=100), nullable=True))
    op.add_column("readings", sa.Column("overall_reading", sa.Text(), nullable=True))

    op.create_table(
        "reading_traditions",
        sa.Column("reading_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tradition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", card_role, nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.CheckConstraint("display_order >= 0", name="ck_reading_traditions_display_order_nonnegative"),
        sa.ForeignKeyConstraint(["reading_id"], ["readings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tradition_id"], ["traditions.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("reading_id", "tradition_id"),
        sa.UniqueConstraint("reading_id", "display_order", name="uq_reading_traditions_display_order"),
    )
    op.create_index("ix_reading_traditions_tradition_id", "reading_traditions", ["tradition_id"])

    op.add_column(
        "reading_card_draws",
        sa.Column("contributing_tradition_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column("reading_card_draws", sa.Column("interpretation_text", sa.Text(), nullable=True))
    op.create_foreign_key(
        "fk_reading_card_draws_contributing_tradition",
        "reading_card_draws",
        "traditions",
        ["contributing_tradition_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_index(
        "ix_reading_card_draws_contributing_tradition_id",
        "reading_card_draws",
        ["contributing_tradition_id"],
    )

    op.execute(
        sa.text(
            """
            CREATE OR REPLACE FUNCTION prevent_completed_reading_mutation()
            RETURNS trigger
            LANGUAGE plpgsql
            AS $$
                DECLARE parent_status reading_status;
                BEGIN
                IF TG_TABLE_NAME IN ('reading_card_draws', 'reading_traditions') THEN
                    IF TG_OP IN ('DELETE', 'UPDATE') THEN
                        SELECT status INTO parent_status FROM readings WHERE id = OLD.reading_id;
                        IF parent_status = 'completed' THEN
                            RAISE EXCEPTION 'completed reading is immutable' USING ERRCODE = 'check_violation';
                        END IF;
                    END IF;
                    IF TG_OP IN ('INSERT', 'UPDATE') THEN
                        SELECT status INTO parent_status FROM readings WHERE id = NEW.reading_id;
                        IF parent_status = 'completed' THEN
                            RAISE EXCEPTION 'completed reading is immutable' USING ERRCODE = 'check_violation';
                        END IF;
                    END IF;
                END IF;
                IF TG_TABLE_NAME = 'readings' THEN
                    IF TG_OP <> 'INSERT' AND OLD.status = 'completed' THEN
                        RAISE EXCEPTION 'completed readings is immutable' USING ERRCODE = 'check_violation';
                    END IF;
                ELSIF TG_TABLE_NAME = 'reading_card_draws' THEN
                    IF TG_OP <> 'INSERT' AND OLD.status = 'completed' THEN
                        RAISE EXCEPTION 'completed reading_card_draws is immutable' USING ERRCODE = 'check_violation';
                    END IF;
                END IF;
                IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
                RETURN NEW;
                END;
            $$
            """
        )
    )
    op.execute(
        sa.text(
            """
            CREATE TRIGGER reading_traditions_completed_immutable
            BEFORE INSERT OR UPDATE OR DELETE ON reading_traditions
            FOR EACH ROW EXECUTE FUNCTION prevent_completed_reading_mutation()
            """
        )
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER reading_traditions_completed_immutable ON reading_traditions")
    op.drop_index("ix_reading_card_draws_contributing_tradition_id", table_name="reading_card_draws")
    op.drop_constraint("fk_reading_card_draws_contributing_tradition", "reading_card_draws", type_="foreignkey")
    op.drop_column("reading_card_draws", "interpretation_text")
    op.drop_column("reading_card_draws", "contributing_tradition_id")
    op.drop_index("ix_reading_traditions_tradition_id", table_name="reading_traditions")
    op.drop_table("reading_traditions")
    for column in ("overall_reading", "provider_version", "provider_name", "selection_mode", "question"):
        op.drop_column("readings", column)
    bind = op.get_bind()
    reading_selection_mode.drop(bind, checkfirst=False)
