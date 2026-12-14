"""Tests for atomic seat assignment boundaries."""

from sqlalchemy import select

from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.service import TrainService
from app.models.train import SeatClass, Train
from app.seed.network import seed_full_network
from app.services.inventory import InsufficientInventoryError, assign_available_seats


def _seeded_service(db_session) -> TrainService:
    seed_full_network(db_session)
    return db_session.scalar(
        select(TrainService).join(Train).where(Train.number == "12001")
    )


def test_assignment_marks_exactly_requested_seats_sold(db_session):
    service = _seeded_service(db_session)
    assigned = assign_available_seats(
        db_session,
        service_id=service.id,
        seat_class=SeatClass.SLEEPER,
        quantity=2,
        booking_id="booking-1",
    )

    assert len(assigned) == 2
    assert {row.status for row in assigned} == {InventoryStatus.SOLD}
    assert {row.booking_id for row in assigned} == {"booking-1"}


def test_assignment_fails_without_partial_mutation(db_session):
    service = _seeded_service(db_session)
    try:
        assign_available_seats(
            db_session,
            service_id=service.id,
            seat_class=SeatClass.SLEEPER,
            quantity=9,
            booking_id="booking-2",
        )
    except InsufficientInventoryError:
        pass
    else:
        raise AssertionError("expected insufficient inventory")

    assert (
        db_session.scalar(
            select(ServiceSeatInventory).where(
                ServiceSeatInventory.service_id == service.id,
                ServiceSeatInventory.status == InventoryStatus.SOLD,
            )
        )
        is None
    )


def test_assignment_does_not_commit_caller_transaction(db_session):
    service = _seeded_service(db_session)
    assign_available_seats(
        db_session,
        service_id=service.id,
        seat_class=SeatClass.SLEEPER,
        quantity=1,
        booking_id="booking-3",
    )
    assert db_session.in_transaction()


def test_transaction_failure_rolls_back_seat_assignment(db_session):
    service = _seeded_service(db_session)
    try:
        with db_session.begin_nested():
            assign_available_seats(
                db_session,
                service_id=service.id,
                seat_class=SeatClass.SLEEPER,
                quantity=1,
                booking_id="booking-rollback",
            )
            raise RuntimeError("simulated ticket write failure")
    except RuntimeError:
        pass

    assert (
        db_session.scalar(
            select(ServiceSeatInventory).where(
                ServiceSeatInventory.service_id == service.id,
                ServiceSeatInventory.booking_id == "booking-rollback",
            )
        )
        is None
    )


def test_second_allocation_cannot_use_seats_already_sold(db_session):
    service = _seeded_service(db_session)
    assign_available_seats(
        db_session,
        service_id=service.id,
        seat_class=SeatClass.SLEEPER,
        quantity=8,
        booking_id="booking-capacity",
    )

    try:
        assign_available_seats(
            db_session,
            service_id=service.id,
            seat_class=SeatClass.SLEEPER,
            quantity=1,
            booking_id="booking-overflow",
        )
    except InsufficientInventoryError:
        pass
    else:
        raise AssertionError("expected sold inventory to be unavailable")
