"""Queries for sellable seats on dated train services."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.seat import Seat
from app.models.train import Coach, SeatClass


def available_seat_counts(session: Session, service_id: str) -> dict[SeatClass, int]:
    """Return currently available physical seats grouped by passenger class."""
    rows = session.execute(
        select(Coach.seat_class, func.count(ServiceSeatInventory.id))
        .join(Seat, Seat.coach_id == Coach.id)
        .join(ServiceSeatInventory, ServiceSeatInventory.seat_id == Seat.id)
        .where(
            ServiceSeatInventory.service_id == service_id,
            ServiceSeatInventory.status == InventoryStatus.AVAILABLE,
        )
        .group_by(Coach.seat_class)
    ).all()
    return {seat_class: int(count) for seat_class, count in rows}


def available_seat_total(session: Session, service_id: str) -> int:
    """Return the total number of available physical seats for a service."""
    return sum(available_seat_counts(session, service_id).values())
