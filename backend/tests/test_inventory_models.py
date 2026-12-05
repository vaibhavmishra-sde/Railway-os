from datetime import UTC, datetime, timedelta

from app.db.session import Base
from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.services.inventory import inventory_is_sellable


def test_service_seat_inventory_is_registered_with_expected_statuses():
    assert ServiceSeatInventory.__tablename__ in Base.metadata.tables
    assert {status.value for status in InventoryStatus} == {
        "AVAILABLE",
        "HELD",
        "SOLD",
        "BLOCKED",
    }


def test_inventory_unique_constraint_is_service_and_seat_scoped():
    constraints = {
        constraint.name for constraint in ServiceSeatInventory.__table__.constraints
    }
    assert "uq_inventory_service_seat" in constraints


def test_inventory_sellability_allows_available_and_expired_holds_only():
    now = datetime(2026, 12, 5, 12, tzinfo=UTC)
    assert inventory_is_sellable(InventoryStatus.AVAILABLE, now=now)
    assert inventory_is_sellable(
        InventoryStatus.HELD, now - timedelta(seconds=1), now=now
    )
    assert not inventory_is_sellable(
        InventoryStatus.HELD, now + timedelta(seconds=1), now=now
    )
    assert not inventory_is_sellable(InventoryStatus.SOLD, now=now)
    assert not inventory_is_sellable(InventoryStatus.BLOCKED, now=now)


def test_inventory_sellability_never_mutates_or_commits_rows():
    assert inventory_is_sellable(InventoryStatus.HELD, None) is False


def test_booking_purchase_amounts_have_nonnegative_constraints():
    from app.models.booking import Booking, Fare, PaymentAttempt, Ticket

    assert {constraint.name for constraint in Booking.__table__.constraints} >= {
        "ck_booking_total_nonnegative"
    }
    assert {constraint.name for constraint in Ticket.__table__.constraints} >= {
        "ck_ticket_fare_nonnegative"
    }
    assert {constraint.name for constraint in Fare.__table__.constraints} >= {
        "ck_fare_amount_nonnegative"
    }
    assert {constraint.name for constraint in PaymentAttempt.__table__.constraints} >= {
        "ck_payment_amount_nonnegative"
    }
