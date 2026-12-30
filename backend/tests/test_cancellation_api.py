from sqlalchemy import select

from app.models.booking import Booking
from app.models.inventory import InventoryStatus, ServiceSeatInventory
from app.models.service import TrainService
from app.models.train import Train
from app.seed.network import seed_full_network


def _seeded_service(db_session):
    seed_full_network(db_session)
    return db_session.scalar(
        select(TrainService).join(Train).where(Train.number == "12001")
    )


def test_cancellation_releases_sold_inventory_and_marks_tickets_cancelled(
    authenticated_client, db_session
):
    service = _seeded_service(db_session)
    created = authenticated_client.post(
        "/api/v1/bookings",
        json={
            "service_id": service.id,
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "travellers": [{"full_name": "Ada Lovelace"}],
        },
    ).json()

    response = authenticated_client.post(
        f"/api/v1/bookings/{created['booking_id']}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["booking_status"] == "CANCELLED"
    assert response.json()["released_seats"] == 1
    inventory = db_session.scalar(
        select(ServiceSeatInventory).where(
            ServiceSeatInventory.booking_id.is_(None),
            ServiceSeatInventory.status == InventoryStatus.AVAILABLE,
        )
    )
    assert inventory is not None
    booking = db_session.get(Booking, created["booking_id"])
    assert booking.status.value == "CANCELLED"
    assert (
        authenticated_client.post(
            f"/api/v1/bookings/{created['booking_id']}/cancel"
        ).status_code
        == 409
    )


def test_cancellation_requires_booking_owner(client, authenticated_client, db_session):
    service = _seeded_service(db_session)
    created = authenticated_client.post(
        "/api/v1/bookings",
        json={
            "service_id": service.id,
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "travellers": [{"full_name": "Ada Lovelace"}],
        },
    ).json()
    client.headers.pop("Authorization", None)
    assert (
        client.post(f"/api/v1/bookings/{created['booking_id']}/cancel").status_code
        == 401
    )
