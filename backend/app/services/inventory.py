"""Queries for sellable seats on dated train services."""

from datetime import UTC, datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.seat import Seat
from app.models.train import Coach, SeatClass


class InsufficientInventoryError(ValueError):
    """Raised when a booking requests more seats than can be assigned."""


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


def assign_available_seats(
    session: Session,
    *,
    service_id: str,
    seat_class: SeatClass,
    quantity: int,
    booking_id: str,
) -> list[ServiceSeatInventory]:
    """Assign sellable seats inside the caller's transaction using row locks.

    PostgreSQL ``FOR UPDATE`` prevents concurrent booking transactions from
    selecting the same inventory rows. This function never commits.
    """
    if quantity < 1:
        raise ValueError("quantity must be at least one")

    now = datetime.now(UTC)
    candidates = session.scalars(
        select(ServiceSeatInventory)
        .join(Seat, ServiceSeatInventory.seat_id == Seat.id)
        .join(Coach, Seat.coach_id == Coach.id)
        .where(
            ServiceSeatInventory.service_id == service_id,
            Coach.seat_class == seat_class,
            or_(
                ServiceSeatInventory.status == InventoryStatus.AVAILABLE,
                and_(
                    ServiceSeatInventory.status == InventoryStatus.HELD,
                    ServiceSeatInventory.held_until <= now,
                ),
            ),
        )
        .order_by(ServiceSeatInventory.id)
        .with_for_update()
    ).all()
    if len(candidates) < quantity:
        raise InsufficientInventoryError(
            f"Only {len(candidates)} {seat_class.value} seat(s) are available"
        )

    assigned = candidates[:quantity]
    for inventory in assigned:
        inventory.status = InventoryStatus.SOLD
        inventory.booking_id = booking_id
        inventory.held_until = None
    session.flush()
    return assigned


def settle_held_seats(
    session: Session, *, booking_id: str, payment_succeeded: bool
) -> int:
    """Finalize or release a booking's held seats without committing.

    The rows are locked before changing state so payment settlement and seat
    release remain part of the caller's single transaction.
    """
    held_rows = session.scalars(
        select(ServiceSeatInventory)
        .where(
            ServiceSeatInventory.booking_id == booking_id,
            ServiceSeatInventory.status == InventoryStatus.HELD,
        )
        .with_for_update()
    ).all()
    for inventory in held_rows:
        inventory.status = (
            InventoryStatus.SOLD if payment_succeeded else InventoryStatus.AVAILABLE
        )
        if not payment_succeeded:
            inventory.booking_id = None
            inventory.held_until = None
    session.flush()
    return len(held_rows)


def release_sold_seats(session: Session, *, booking_id: str) -> int:
    """Return a confirmed booking's sold seats to inventory in one transaction."""
    sold_rows = session.scalars(
        select(ServiceSeatInventory)
        .where(
            ServiceSeatInventory.booking_id == booking_id,
            ServiceSeatInventory.status == InventoryStatus.SOLD,
        )
        .with_for_update()
    ).all()
    for inventory in sold_rows:
        inventory.status = InventoryStatus.AVAILABLE
        inventory.booking_id = None
        inventory.held_until = None
    session.flush()
    return len(sold_rows)
