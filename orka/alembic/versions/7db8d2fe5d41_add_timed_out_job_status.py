"""add timed out job status

Revision ID: 7db8d2fe5d41
Revises: f4f11f70ba00
Create Date: 2026-07-18 08:59:35.553541

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7db8d2fe5d41'
down_revision: Union[str, Sequence[str], None] = 'f4f11f70ba00'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TYPE jobstatus ADD VALUE 'TIMED_OUT';")
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
