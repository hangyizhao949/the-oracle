"""Create the empty baseline revision.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-11-17
"""

from collections.abc import Sequence

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "0001_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Establish the Alembic revision baseline."""


def downgrade() -> None:
    """Remove the Alembic revision baseline."""
