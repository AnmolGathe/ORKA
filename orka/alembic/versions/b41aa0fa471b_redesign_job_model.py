"""redesign job model

Revision ID: b41aa0fa471b
Revises: 6215534c1655
Create Date: 2026-07-05 13:41:32.696390
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "b41aa0fa471b"
down_revision: Union[str, Sequence[str], None] = "6215534c1655"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    job_type_enum = sa.Enum("HTTP_PROBE", name="job_type_enum")
    job_type_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "jobs",
        sa.Column("name", sa.String(), nullable=True),
    )

    op.add_column(
        "jobs",
        sa.Column("job_type", job_type_enum, nullable=True),
    )

    op.add_column(
        "jobs",
        sa.Column(
            "parameters",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
    )

    op.drop_column("jobs", "payload")


def downgrade() -> None:
    """Downgrade schema."""

    op.add_column(
        "jobs",
        sa.Column(
            "payload",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
    )

    op.drop_column("jobs", "parameters")
    op.drop_column("jobs", "job_type")
    op.drop_column("jobs", "name")

    job_type_enum = sa.Enum("HTTP_PROBE", name="job_type_enum")
    job_type_enum.drop(op.get_bind(), checkfirst=True)