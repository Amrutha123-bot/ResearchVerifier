"""enforce one evaluation per verdict

Revision ID: b330aeb7a3a4
Revises: 19d007ffc1f4
"""

from typing import Sequence, Union

from alembic import op

revision: str = "b330aeb7a3a4"
down_revision: Union[str, Sequence[str], None] = "19d007ffc1f4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_eval_scores_verdict_id", table_name="eval_scores")
    op.create_unique_constraint(
        "uq_eval_scores_verdict_id",
        "eval_scores",
        ["verdict_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_eval_scores_verdict_id",
        "eval_scores",
        type_="unique",
    )
    op.create_index(
        "ix_eval_scores_verdict_id",
        "eval_scores",
        ["verdict_id"],
        unique=False,
    )