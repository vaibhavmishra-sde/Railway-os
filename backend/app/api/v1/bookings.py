"""Booking quote endpoints."""

import logging
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.auth import current_user
from app.api.v1.schemas import (
    BookingCreate,
    BookingQuoteRequest,
    BookingQuoteResponse,
    BookingResponse,
    CancellationResponse,
    PaymentRequest,
    PaymentResponse,
    TicketResponse,
)
from app.db.session import get_db
from app.models.booking import (
    Booking,
    BookingStatus,
    Fare,
    PaymentAttempt,
    PaymentAttemptStatus,
    Ticket,
    Traveller,
)
from app.models.identity import User
from app.models.service import ServiceStatus, TrainService
from app.models.station import Station
from app.services.booking import transition_booking
from app.services.cancellation_policy import refund_quote
from app.services.fare import calculate_fares
from app.services.inventory import (
    assign_available_seats,
    available_seat_counts,
    release_sold_seats,
    settle_held_seats,
)
from app.services.payment import (
    IdempotencyConflict,
    ensure_same_idempotent_request,
    normalize_idempotency_key,
    payment_request_fingerprint,
    transition_payment,
)
from app.services.pnr import generate_pnr

router = APIRouter(prefix="/bookings", tags=["bookings"])
logger = logging.getLogger("railwayos.bookings")


def _get_validated_service(
    db: Session, service_id: str, origin: str, destination: str
) -> tuple[TrainService, object, object]:
    service = db.get(TrainService, service_id)
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service not found")
    if service.status == ServiceStatus.CANCELLED:
        raise HTTPException(status.HTTP_409_CONFLICT, "Service is cancelled")
    stops = {stop.station.code: stop for stop in service.service_stops}
    origin_stop = stops.get(origin)
    destination_stop = stops.get(destination)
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
    return service, origin_stop, destination_stop


def _booking_fingerprint(payload: BookingCreate) -> str:
    """Create a stable fingerprint excluding the replay-control key itself."""
    request_data = payload.model_dump(mode="json", exclude={"idempotency_key"})
    return payment_request_fingerprint(request_data)


def _booking_response(db: Session, booking: Booking) -> BookingResponse:
    """Build a booking response from persisted records."""
    tickets = db.scalars(
        select(Ticket).where(Ticket.booking_id == booking.id).order_by(Ticket.id)
    ).all()
    service = db.get(TrainService, booking.service_id)
    fare = db.scalar(select(Fare).where(Fare.booking_id == booking.id))
    origin = db.get(Station, tickets[0].boarding_station_id)
    destination = db.get(Station, tickets[0].arrival_station_id)
    seat_class = fare.seat_class
    traveller_names = {
        traveller.id: traveller.full_name
        for traveller in db.scalars(
            select(Traveller).where(
                Traveller.id.in_([ticket.traveller_id for ticket in tickets])
            )
        )
    }
    return BookingResponse(
        booking_id=booking.id,
        pnr=booking.pnr,
        status=booking.status.value,
        service_id=booking.service_id,
        service_date=service.service_date,
        origin=origin.code,
        destination=destination.code,
        seat_class=seat_class,
        total_amount_minor=booking.total_amount_minor,
        tickets=[
            TicketResponse(
                ticket_id=ticket.id,
                traveller_id=ticket.traveller_id,
                seat_id=ticket.seat_id,
                fare_amount_minor=ticket.fare_amount_minor,
                traveller_name=traveller_names[ticket.traveller_id],
            )
            for ticket in tickets
        ],
    )


@router.post("/quote", response_model=BookingQuoteResponse)
def create_booking_quote(
    payload: BookingQuoteRequest,
    db: Session = Depends(get_db),  # noqa: B008
) -> BookingQuoteResponse:
    """Validate a direct journey and return a current, non-reserving quote."""
    service, _, _ = _get_validated_service(
        db, payload.service_id, payload.origin, payload.destination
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


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(current_user),  # noqa: B008
) -> BookingResponse:
    """Create a confirmed booking and assign its seats in one transaction."""
    idempotency_key = None
    fingerprint = None
    if payload.idempotency_key is not None:
        try:
            idempotency_key = normalize_idempotency_key(payload.idempotency_key)
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc
        fingerprint = _booking_fingerprint(payload)
        existing = db.scalar(
            select(Booking).where(
                Booking.user_id == user.id,
                Booking.idempotency_key == idempotency_key,
            )
        )
        if existing is not None:
            try:
                ensure_same_idempotent_request(
                    existing.idempotency_fingerprint or "", fingerprint
                )
            except IdempotencyConflict as exc:
                raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
            logger.info("booking replay booking_id=%s user_id=%s", existing.id, user.id)
            return _booking_response(db, existing)

    service, origin_stop, destination_stop = _get_validated_service(
        db, payload.service_id, payload.origin, payload.destination
    )
    fare = calculate_fares(service.route.total_distance_km, [payload.seat_class])[
        payload.seat_class
    ]
    booking = Booking(
        user_id=user.id,
        service_id=service.id,
        status=BookingStatus.CONFIRMED,
        total_amount_minor=fare * len(payload.travellers),
        idempotency_key=idempotency_key,
        idempotency_fingerprint=fingerprint,
    )
    db.add(booking)
    db.flush()
    booking.pnr = generate_pnr(
        lambda candidate: db.scalar(select(Booking.id).where(Booking.pnr == candidate))
        is None
    )
    assigned = assign_available_seats(
        db,
        service_id=service.id,
        seat_class=payload.seat_class,
        quantity=len(payload.travellers),
        booking_id=booking.id,
    )
    db.add(
        Fare(
            booking_id=booking.id,
            seat_class=payload.seat_class.value,
            amount_minor=booking.total_amount_minor,
        )
    )
    for traveller_payload, inventory in zip(payload.travellers, assigned, strict=False):
        traveller = Traveller(booking_id=booking.id, **traveller_payload.model_dump())
        db.add(traveller)
        db.flush()
        ticket = Ticket(
            booking_id=booking.id,
            traveller_id=traveller.id,
            seat_id=inventory.seat_id,
            boarding_station_id=origin_stop.station_id,
            arrival_station_id=destination_stop.station_id,
            status="CONFIRMED",
            fare_amount_minor=fare,
        )
        db.add(ticket)
        db.flush()
    db.commit()
    logger.info(
        "booking created booking_id=%s pnr=%s user_id=%s",
        booking.id,
        booking.pnr,
        user.id,
    )
    return _booking_response(db, booking)


@router.get("", response_model=list[BookingResponse])
def list_bookings(
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(current_user),  # noqa: B008
) -> list[BookingResponse]:
    """List only bookings owned by the authenticated passenger."""
    bookings = db.scalars(
        select(Booking)
        .where(Booking.user_id == user.id)
        .order_by(Booking.created_at.desc())
    ).all()
    return [_booking_response(db, booking) for booking in bookings]


@router.get("/pnr/{pnr}", response_model=BookingResponse)
def get_booking_by_pnr(
    pnr: str,
    db: Session = Depends(get_db),  # noqa: B008
) -> BookingResponse:
    """Look up a booking by public PNR without exposing account identity."""
    booking = db.scalar(select(Booking).where(Booking.pnr == pnr.strip().upper()))
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return _booking_response(db, booking)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: str,
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(current_user),  # noqa: B008
) -> BookingResponse:
    """Return a booking only to its owning passenger."""
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return _booking_response(db, booking)


@router.post("/{booking_id}/payment", response_model=PaymentResponse)
def settle_payment(
    booking_id: str,
    payload: PaymentRequest,
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(current_user),  # noqa: B008
) -> PaymentResponse:
    """Settle a pending simulated payment and finalize or release held seats."""
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    if booking.status != BookingStatus.PAYMENT_PENDING:
        raise HTTPException(status.HTTP_409_CONFLICT, "Booking is not awaiting payment")
    succeeded = payload.outcome == "success"
    target_booking_status = (
        BookingStatus.CONFIRMED if succeeded else BookingStatus.PAYMENT_FAILED
    )
    target_payment_status = (
        PaymentAttemptStatus.SUCCEEDED if succeeded else PaymentAttemptStatus.FAILED
    )
    payment = PaymentAttempt(
        booking_id=booking.id,
        amount_minor=booking.total_amount_minor,
        status=PaymentAttemptStatus.CREATED,
    )
    db.add(payment)
    transition_payment(payment.status, target_payment_status)
    payment.status = target_payment_status
    transition_booking(booking.status, target_booking_status)
    booking.status = target_booking_status
    released = settle_held_seats(db, booking_id=booking.id, payment_succeeded=succeeded)
    db.commit()
    logger.info(
        "payment settled booking_id=%s outcome=%s released_seats=%s",
        booking.id,
        payload.outcome,
        released,
    )
    return PaymentResponse(
        booking_id=booking.id,
        booking_status=booking.status.value,
        payment_status=payment.status.value,
        released_seats=0 if succeeded else released,
    )


@router.post("/{booking_id}/cancel", response_model=CancellationResponse)
def cancel_booking(
    booking_id: str,
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(current_user),  # noqa: B008
) -> CancellationResponse:
    """Cancel an owned confirmed booking and release its sold seats atomically."""
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    if booking.status != BookingStatus.CONFIRMED:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Only confirmed bookings can be cancelled"
        )
    service = db.get(TrainService, booking.service_id)
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service not found")
    departure = next(
        (
            stop.scheduled_departure
            for stop in service.service_stops
            if stop.scheduled_departure
        ),
        None,
    )
    if departure is None:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Service has no scheduled departure"
        )
    departure_at = datetime.combine(service.service_date, departure, tzinfo=UTC)
    quote = refund_quote(
        total_amount_minor=booking.total_amount_minor,
        departure_at=departure_at,
        now=datetime.now(UTC),
    )
    transition_booking(booking.status, BookingStatus.CANCELLED)
    booking.status = BookingStatus.CANCELLED
    released = release_sold_seats(db, booking_id=booking.id)
    for ticket in db.scalars(
        select(Ticket).where(Ticket.booking_id == booking.id)
    ).all():
        ticket.status = "CANCELLED"
    db.commit()
    logger.info(
        "booking cancelled booking_id=%s released_seats=%s", booking.id, released
    )
    return CancellationResponse(
        booking_id=booking.id,
        booking_status=booking.status.value,
        released_seats=released,
        refund_eligible=quote.eligible,
        refundable_amount_minor=quote.refundable_amount_minor,
        cancellation_fee_minor=quote.fee_amount_minor,
        refund_reason=quote.reason,
    )
