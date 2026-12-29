"""Add reusable structured editorial content for Oracle Cards."""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0007_cultural_knowledge_content"
down_revision: str | None = "0006_mock_reading_engine"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "oracle_cards",
        sa.Column("interpretation_content", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("oracle_cards", "interpretation_content")
