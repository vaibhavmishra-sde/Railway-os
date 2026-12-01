"""Store the request fingerprint for idempotent booking retries."""

import sqlalchemy as sa
from alembic import op

revision = "20261201_01"
down_revision = "20261126_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "bookings", sa.Column("idempotency_fingerprint", sa.String(64), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("bookings", "idempotency_fingerprint")
