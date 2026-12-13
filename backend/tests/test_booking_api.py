"""Contract tests for confirmed booking creation."""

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


def test_booking_creates_pnr_tickets_and_sold_inventory(
    authenticated_client, db_session
):
    service = _seeded_service(db_session)
    response = authenticated_client.post(
        "/api/v1/bookings",
        json={
            "service_id": service.id,
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "travellers": [{"full_name": "Ada Lovelace"}],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["pnr"].startswith("RO")
    assert len(body["pnr"]) == 10
    assert body["status"] == "CONFIRMED"
    assert body["total_amount_minor"] == 1023
    assert len(body["tickets"]) == 1
    assert body["tickets"][0]["traveller_name"] == "Ada Lovelace"
    assert (
        authenticated_client.get(f"/api/v1/bookings/{body['booking_id']}").status_code
        == 200
    )
    assert authenticated_client.get("/api/v1/bookings").json()[0]["pnr"] == body["pnr"]
    assert (
        authenticated_client.get(f"/api/v1/bookings/pnr/{body['pnr']}").status_code
        == 200
    )
    sold = db_session.scalar(
        select(ServiceSeatInventory).where(
            ServiceSeatInventory.booking_id == body["booking_id"],
            ServiceSeatInventory.status == InventoryStatus.SOLD,
        )
    )
    assert sold is not None


def test_booking_requires_authentication(client):
    response = client.post(
        "/api/v1/bookings",
        json={
            "service_id": "missing",
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "travellers": [{"full_name": "Ada Lovelace"}],
        },
    )

    assert response.status_code == 401


def test_booking_rejects_invalid_traveller_name(authenticated_client):
    response = authenticated_client.post(
        "/api/v1/bookings",
        json={
            "service_id": "missing",
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "travellers": [{"full_name": " "}],
        },
    )

    assert response.status_code == 422


def test_booking_replay_returns_original_without_new_seat_assignment(
    authenticated_client, db_session
):
    service = _seeded_service(db_session)
    payload = {
        "service_id": service.id,
        "origin": "NCR",
        "destination": "CST",
        "seat_class": "SLEEPER",
        "idempotency_key": "checkout-67-001",
        "travellers": [{"full_name": "Ada Lovelace"}],
    }

    first = authenticated_client.post("/api/v1/bookings", json=payload)
    replay = authenticated_client.post("/api/v1/bookings", json=payload)

    assert first.status_code == 201
    assert replay.status_code == 201
    assert replay.json() == first.json()
    assert db_session.query(Booking).count() == 1


def test_booking_rejects_reused_key_with_changed_request(
    authenticated_client, db_session
):
    service = _seeded_service(db_session)
    payload = {
        "service_id": service.id,
        "origin": "NCR",
        "destination": "CST",
        "seat_class": "SLEEPER",
        "idempotency_key": "checkout-67-002",
        "travellers": [{"full_name": "Ada Lovelace"}],
    }

    first = authenticated_client.post("/api/v1/bookings", json=payload)
    changed = {**payload, "travellers": [{"full_name": "Grace Hopper"}]}
    conflict = authenticated_client.post("/api/v1/bookings", json=changed)

    assert first.status_code == 201
    assert conflict.status_code == 409
    assert "different" in conflict.json()["detail"]
    assert db_session.query(Booking).count() == 1
