"""update job status lifecycle

Revision ID: 6215534c1655
Revises: b42e718a3203
Create Date: 2026-06-17 17:18:47.223327
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6215534c1655"
down_revision: Union[str, Sequence[str], None] = "b42e718a3203"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TYPE jobstatus
        ADD VALUE IF NOT EXISTS 'QUEUED';
        """
    )

    op.execute(
        """
        ALTER TYPE jobstatus
        RENAME VALUE 'SUCCESS' TO 'COMPLETED';
        """
    )


def downgrade() -> None:
    pass