"""Support claim verification outbox events and verdict confidence.

Revision ID: d91f4c7a2b60
Revises: ca68d15511fc
"""

from alembic import op
import sqlalchemy as sa


revision = "d91f4c7a2b60"
down_revision = "ca68d15511fc"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "outbox_events",
        sa.Column(
            "aggregate_type",
            sa.String(length=20),
            server_default="document",
            nullable=False,
        ),
    )

    op.drop_constraint(
        "outbox_events_aggregate_id_fkey",
        "outbox_events",
        type_="foreignkey",
    )

    op.add_column(
        "verdicts",
        sa.Column("confidence", sa.Float(), nullable=True),
    )


def downgrade() -> None:
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM outbox_events
                WHERE aggregate_type IS DISTINCT FROM 'document'
            ) THEN
                RAISE EXCEPTION
                    'Cannot downgrade: non-document outbox events exist.';
            END IF;
        END
        $$;
    """)

    op.create_foreign_key(
        "outbox_events_aggregate_id_fkey",
        "outbox_events",
        "documents",
        ["aggregate_id"],
        ["id"],
    )

    op.drop_column("outbox_events", "aggregate_type")
    op.drop_column("verdicts", "confidence")
