"""Booking quote endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.schemas import BookingQuoteRequest, BookingQuoteResponse
from app.db.session import get_db
from app.models.service import ServiceStatus, TrainService
from app.services.fare import calculate_fares
from app.services.inventory import available_seat_counts

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("/quote", response_model=BookingQuoteResponse)
def create_booking_quote(
    payload: BookingQuoteRequest,
    db: Session = Depends(get_db),  # noqa: B008
) -> BookingQuoteResponse:
    """Validate a direct journey and return a current, non-reserving quote."""
    service = db.get(TrainService, payload.service_id)
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service not found")
    if service.status == ServiceStatus.CANCELLED:
        raise HTTPException(status.HTTP_409_CONFLICT, "Service is cancelled")

    stops = {stop.station.code: stop for stop in service.service_stops}
    origin_stop = stops.get(payload.origin)
    destination_stop = stops.get(payload.destination)
    if origin_stop is None or destination_stop is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Origin and destination must be stops on this service",
        )
    if origin_stop.stop_sequence >= destination_stop.stop_sequence:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "Origin must occur before destination",
        )

    available_seats = available_seat_counts(db, service.id).get(payload.seat_class, 0)
    if available_seats < payload.passenger_count:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Not enough seats available in the requested class",
        )
    fare = calculate_fares(service.route.total_distance_km, [payload.seat_class])[
        payload.seat_class
    ]
    return BookingQuoteResponse(
        service_id=service.id,
        service_date=service.service_date,
        origin=payload.origin,
        destination=payload.destination,
        seat_class=payload.seat_class,
        passenger_count=payload.passenger_count,
        fare_per_passenger_minor=fare,
        total_amount_minor=fare * payload.passenger_count,
        available_seats=available_seats,
    )
