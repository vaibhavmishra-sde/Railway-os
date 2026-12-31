"""Persist RAC and waitlist entries."""

import sqlalchemy as sa
from alembic import op

revision = "20261231_01"
down_revision = "20261201_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    queue_type = sa.Enum("RAC", "WAITLIST", name="waitlist_type_enum")
    status = sa.Enum("QUEUED", "PROMOTED", "CANCELLED", name="waitlist_status_enum")
    op.create_table(
        "waitlist_entries",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("service_id", sa.String(36), nullable=False),
        sa.Column("booking_id", sa.String(36), nullable=False),
        sa.Column("seat_class", sa.String(30), nullable=False),
        sa.Column("passenger_count", sa.Integer(), nullable=False),
        sa.Column("queue_type", queue_type, nullable=False),
        sa.Column("status", status, nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["service_id"], ["train_services.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["booking_id"], ["bookings.id"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "service_id", "queue_type", "position", name="uq_waitlist_position"
        ),
    )
    op.create_index(
        "ix_waitlist_entries_service_id", "waitlist_entries", ["service_id"]
    )
    op.create_index(
        "ix_waitlist_entries_booking_id", "waitlist_entries", ["booking_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_waitlist_entries_booking_id", table_name="waitlist_entries")
    op.drop_index("ix_waitlist_entries_service_id", table_name="waitlist_entries")
    op.drop_table("waitlist_entries")
    sa.Enum(name="waitlist_status_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="waitlist_type_enum").drop(op.get_bind(), checkfirst=True)
