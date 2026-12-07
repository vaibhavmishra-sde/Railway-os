"""Contract tests for availability-checked booking quotes."""

from sqlalchemy import select

from app.models.service import TrainService
from app.models.train import Train
from app.seed.network import seed_full_network


def _seeded_service(db_session) -> TrainService:
    seed_full_network(db_session)
    return db_session.scalar(
        select(TrainService).join(Train).where(Train.number == "12001")
    )


def test_quote_prices_a_valid_journey_and_rechecks_inventory(client, db_session):
    service = _seeded_service(db_session)

    response = client.post(
        "/api/v1/bookings/quote",
        json={
            "service_id": service.id,
            "origin": "NCR",
            "destination": "CST",
            "seat_class": "SLEEPER",
            "passenger_count": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 8
    assert response.json()["fare_per_passenger_minor"] == 1023
    assert response.json()["total_amount_minor"] == 2046


def test_quote_rejects_reverse_journey(client, db_session):
    service = _seeded_service(db_session)

    response = client.post(
        "/api/v1/bookings/quote",
        json={
            "service_id": service.id,
            "origin": "CST",
            "destination": "NCR",
            "seat_class": "SLEEPER",
        },
    )

    assert response.status_code == 422
    assert "before" in response.json()["detail"]


def test_quote_rejects_station_not_on_service(client, db_session):
    service = _seeded_service(db_session)

    response = client.post(
        "/api/v1/bookings/quote",
        json={
            "service_id": service.id,
            "origin": "NCR",
            "destination": "NOPE",
            "seat_class": "SLEEPER",
        },
    )

    assert response.status_code == 422
