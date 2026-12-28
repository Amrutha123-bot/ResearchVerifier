"""add unclassified evidence classification"""

from alembic import op


revision = "23edf0817f6a"
down_revision = "209b0b7fd1e9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TYPE evidenceclassification "
        "ADD VALUE IF NOT EXISTS 'unclassified'"
    )


def downgrade() -> None:
    # PostgreSQL does not support removing an enum value directly.
    # Keep the value to avoid unsafe table/type reconstruction.
    pass