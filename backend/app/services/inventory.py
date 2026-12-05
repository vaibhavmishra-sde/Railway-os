"""Queries for sellable seats on dated train services."""

from datetime import UTC, datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.seat import Seat
from app.models.train import Coach, SeatClass


def inventory_is_sellable(
    status: InventoryStatus,
    held_until: datetime | None = None,
    *,
    now: datetime | None = None,
) -> bool:
    """Return whether an inventory row can be offered for a new booking.

    Expired holds are sellable again, but this read-only policy function does
    not mutate the row or commit a transaction. The booking command owns that
    state transition and transaction boundary.
    """
    if status == InventoryStatus.AVAILABLE:
        return True
    if status != InventoryStatus.HELD or held_until is None:
        return False
    reference = now or datetime.now(UTC)
    return held_until <= reference


def available_seat_counts(session: Session, service_id: str) -> dict[SeatClass, int]:
    """Return currently sellable physical seats grouped by passenger class."""
    now = datetime.now(UTC)
    rows = session.execute(
        select(Coach.seat_class, func.count(ServiceSeatInventory.id))
        .join(Seat, Seat.coach_id == Coach.id)
        .join(ServiceSeatInventory, ServiceSeatInventory.seat_id == Seat.id)
        .where(
            ServiceSeatInventory.service_id == service_id,
            or_(
                ServiceSeatInventory.status == InventoryStatus.AVAILABLE,
                and_(
                    ServiceSeatInventory.status == InventoryStatus.HELD,
                    ServiceSeatInventory.held_until <= now,
                ),
            ),
        )
        .group_by(Coach.seat_class)
    ).all()
    return {seat_class: int(count) for seat_class, count in rows}


def available_seat_total(session: Session, service_id: str) -> int:
    """Return the total number of available physical seats for a service."""
    return sum(available_seat_counts(session, service_id).values())
