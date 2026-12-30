"""Response models for version 1 endpoints."""

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.service import ServiceStatus
from app.models.train import SeatClass


class HealthResponse(BaseModel):
    """Stable response returned when the API process is available."""

    status: Literal["ok"]
    service: str
    version: str


class LoginRequest(BaseModel):
    """Credentials accepted by the login endpoint."""

    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Short-lived access token response."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_at: datetime


class UserResponse(BaseModel):
    """Safe representation of the authenticated user."""

    id: str
    email: str
    is_active: bool


class StationCreate(BaseModel):
    """Validated input used to create a station."""

    code: str = Field(min_length=2, max_length=10, examples=["NDLS"])
    name: str = Field(min_length=2, max_length=200)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    timezone: str = Field(default="Asia/Kolkata", min_length=1, max_length=50)

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized.isalnum():
            raise ValueError("Station code must contain letters and numbers only")
        return normalized


class StationResponse(BaseModel):
    """Public representation of a railway station."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    city: str
    state: str
    timezone: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TrainCreate(BaseModel):
    """Validated input for a trainset."""

    number: str = Field(min_length=5, max_length=10, examples=["12301"])
    name: str = Field(min_length=2, max_length=200)

    @field_validator("number")
    @classmethod
    def normalize_number(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized.isdigit():
            raise ValueError("Train number must contain digits only")
        return normalized


class CoachCreate(BaseModel):
    """Validated input for a coach attached to a train."""

    coach_number: str = Field(min_length=1, max_length=10, examples=["A1"])
    seat_class: SeatClass
    total_seats: int = Field(ge=1, le=200)

    @field_validator("coach_number")
    @classmethod
    def normalize_coach_number(cls, value: str) -> str:
        return value.strip().upper()


class TrainResponse(BaseModel):
    """Public trainset representation."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    number: str
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CoachResponse(BaseModel):
    """Public representation of one coach in a trainset."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    train_id: str
    coach_number: str
    seat_class: SeatClass
    total_seats: int


class RouteCreate(BaseModel):
    """Validated input for a named synthetic railway route."""

    code: str = Field(min_length=2, max_length=20, examples=["NDLS-BCT"])
    name: str = Field(min_length=2, max_length=200)
    total_distance_km: float = Field(ge=0, le=10_000)

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not all(character.isalnum() or character == "-" for character in normalized):
            raise ValueError(
                "Route code may contain letters, numbers, and hyphens only"
            )
        return normalized


class RouteStopCreate(BaseModel):
    """A station's ordered position along a route."""

    station_id: str
    stop_sequence: int = Field(ge=1)
    distance_from_origin_km: float = Field(ge=0, le=10_000)


class RouteResponse(BaseModel):
    """Public representation of a route."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    total_distance_km: float
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RouteStopResponse(BaseModel):
    """Public representation of one route stop."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    route_id: str
    station_id: str
    stop_sequence: int
    distance_from_origin_km: float


class TrainServiceCreate(BaseModel):
    """Input for a dated train operation over a route."""

    train_id: str
    route_id: str
    service_date: date = Field(examples=["2026-10-01"])


class ServiceStopCreate(BaseModel):
    """A planned station call on a dated service."""

    station_id: str
    stop_sequence: int = Field(ge=1, examples=[1])
    scheduled_arrival: time | None = None
    scheduled_departure: time | None = None
    platform_number: str | None = Field(default=None, max_length=10)


class TrainServiceResponse(BaseModel):
    """Public representation of a dated service."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    train_id: str
    route_id: str
    service_date: date
    status: ServiceStatus
    created_at: datetime
    updated_at: datetime


class TrainServiceDetailResponse(TrainServiceResponse):
    """A service together with its ordered timetable stops."""

    stops: list["ServiceStopResponse"] = Field(default_factory=list)


class ServiceStopResponse(BaseModel):
    """Public representation of one timetable stop."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    service_id: str
    station_id: str
    stop_sequence: int
    scheduled_arrival: time | None
    scheduled_departure: time | None
    platform_number: str | None


class JourneySearchRequest(BaseModel):
    """Inputs for a direct, dated passenger journey search."""

    origin: str = Field(min_length=2, max_length=10, examples=["NDLS"])
    destination: str = Field(min_length=2, max_length=10, examples=["BCT"])
    service_date: date = Field(examples=["2026-10-01"])
    seat_class: SeatClass | None = Field(default=None, examples=["3A"])


class JourneySearchStop(BaseModel):
    """The origin or destination timing selected from a service timetable."""

    station_code: str
    station_name: str
    stop_sequence: int
    scheduled_arrival: time | None
    scheduled_departure: time | None


class JourneySearchResult(BaseModel):
    """A direct service matching one journey search."""

    service_id: str
    train_number: str
    train_name: str
    service_date: date
    origin: JourneySearchStop
    destination: JourneySearchStop
    departure_time: time | None = Field(
        description="Effective departure time at the requested origin"
    )
    arrival_time: time | None = Field(
        description="Effective arrival time at the requested destination"
    )
    duration_minutes: int | None = Field(
        default=None,
        ge=0,
        description="Elapsed journey duration; supports overnight services",
    )
    available_classes: list[SeatClass] = Field(
        default_factory=list,
        description="Distinct coach classes available on the train",
    )
    available_seat_counts: dict[SeatClass, int] = Field(
        default_factory=dict,
        description="Sellable physical seats grouped by passenger class",
    )
    fares: dict[SeatClass, int] = Field(
        default_factory=dict,
        description="Deterministic fare in INR for each available class",
    )


class JourneySearchResponse(BaseModel):
    """Stable envelope for journey search results and pagination metadata."""

    items: list[JourneySearchResult] = Field(default_factory=list)
    origin: str
    destination: str
    service_date: date
    total: int = Field(ge=0)
    offset: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)
    sort: Literal["departure", "duration", "fare"] = "departure"
    descending: bool = False


class BookingQuoteRequest(BaseModel):
    """Inputs required to validate and price one passenger journey quote."""

    service_id: str = Field(min_length=1, max_length=36)
    origin: str = Field(min_length=2, max_length=10)
    destination: str = Field(min_length=2, max_length=10)
    seat_class: SeatClass
    passenger_count: int = Field(default=1, ge=1, le=6)

    @field_validator("origin", "destination")
    @classmethod
    def normalize_station_code(cls, value: str) -> str:
        return value.strip().upper()


class BookingQuoteResponse(BaseModel):
    """A priced, availability-checked quote that is not a seat reservation."""

    service_id: str
    service_date: date
    origin: str
    destination: str
    seat_class: SeatClass
    passenger_count: int
    fare_per_passenger_minor: int
    total_amount_minor: int
    available_seats: int


class TravellerCreate(BaseModel):
    """Passenger details required before a ticket can be issued."""

    full_name: str = Field(min_length=2, max_length=200)
    date_of_birth: date | None = None
    identity_reference: str | None = Field(default=None, max_length=100)

    @field_validator("full_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        name = " ".join(value.split())
        if len(name) < 2:
            raise ValueError("Traveller name must contain at least two characters")
        return name


class BookingCreate(BaseModel):
    """Validated input for creating a confirmed booking and its tickets."""

    service_id: str = Field(min_length=1, max_length=36)
    origin: str = Field(min_length=2, max_length=10)
    destination: str = Field(min_length=2, max_length=10)
    seat_class: SeatClass
    travellers: list[TravellerCreate] = Field(min_length=1, max_length=6)
    idempotency_key: str | None = Field(default=None, max_length=100)
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "service_id": "service-id",
                "origin": "NCR",
                "destination": "CST",
                "seat_class": "SLEEPER",
                "travellers": [{"full_name": "Ada Lovelace"}],
                "idempotency_key": "checkout-001",
            }
        }
    )

    @field_validator("origin", "destination")
    @classmethod
    def normalize_station_code(cls, value: str) -> str:
        return value.strip().upper()


class TicketResponse(BaseModel):
    """Public ticket details returned after seat assignment."""

    ticket_id: str
    traveller_id: str
    seat_id: str
    fare_amount_minor: int
    traveller_name: str


class BookingResponse(BaseModel):
    """Confirmed booking summary returned by the booking command."""

    booking_id: str
    pnr: str
    status: str
    service_id: str
    service_date: date
    origin: str
    destination: str
    seat_class: SeatClass
    total_amount_minor: int
    tickets: list[TicketResponse]


class PaymentRequest(BaseModel):
    """Outcome requested from the deterministic simulated payment provider."""

    outcome: Literal["success", "failure"]
    model_config = ConfigDict(json_schema_extra={"example": {"outcome": "success"}})


class PaymentResponse(BaseModel):
    """Booking/payment state after a simulated settlement attempt."""

    booking_id: str
    booking_status: str
    payment_status: str
    released_seats: int


class CancellationResponse(BaseModel):
    """Booking cancellation result with the simulated refund quote."""

    booking_id: str
    booking_status: str
    released_seats: int
    refund_eligible: bool
    refundable_amount_minor: int
    cancellation_fee_minor: int
    refund_reason: str
