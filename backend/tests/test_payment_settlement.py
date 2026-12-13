"""Tests for simulated payment settlement and held-seat release."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.service import TrainService
from app.models.train import Train
from app.seed.network import seed_full_network
from app.services.inventory import settle_held_seats


def _seeded_service(db_session) -> TrainService:
    seed_full_network(db_session)
    return db_session.scalar(
        select(TrainService).join(Train).where(Train.number == "12001")
    )


def _hold_one_seat(db_session, service_id: str, booking_id: str):
    inventory = db_session.scalar(
        select(ServiceSeatInventory).where(
            ServiceSeatInventory.service_id == service_id,
            ServiceSeatInventory.status == InventoryStatus.AVAILABLE,
        )
    )
    inventory.status = InventoryStatus.HELD
    inventory.booking_id = booking_id
    inventory.held_until = datetime.now(UTC) + timedelta(minutes=10)
    db_session.flush()
    return inventory


def test_failed_payment_releases_held_seat(db_session):
    service = _seeded_service(db_session)
    inventory = _hold_one_seat(db_session, service.id, "booking-failure")

    assert (
        settle_held_seats(
            db_session, booking_id="booking-failure", payment_succeeded=False
        )
        == 1
    )
    assert inventory.status == InventoryStatus.AVAILABLE
    assert inventory.booking_id is None
    assert inventory.held_until is None


def test_successful_payment_converts_held_seat_to_sold(db_session):
    service = _seeded_service(db_session)
    inventory = _hold_one_seat(db_session, service.id, "booking-success")

    assert (
        settle_held_seats(
            db_session, booking_id="booking-success", payment_succeeded=True
        )
        == 1
    )
    assert inventory.status == InventoryStatus.SOLD
    assert inventory.booking_id == "booking-success"
