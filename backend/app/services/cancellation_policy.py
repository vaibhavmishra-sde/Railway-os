"""Deterministic cancellation, refund, and waitlist policy rules."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum


class WaitlistType(StrEnum):
    RAC = "RAC"
    WAITLIST = "WAITLIST"


@dataclass(frozen=True)
class RefundQuote:
    eligible: bool
    refundable_amount_minor: int
    fee_amount_minor: int
    reason: str


@dataclass(frozen=True)
class QueueEntry:
    booking_id: str
    queue_type: WaitlistType
    position: int
    created_at: datetime


CANCELLATION_CUTOFF = timedelta(hours=2)
REFUND_FEE_RATE = 0.10


def refund_quote(
    *, total_amount_minor: int, departure_at: datetime, now: datetime
) -> RefundQuote:
    """Return the simulated refund before any cancellation mutation occurs."""
    if total_amount_minor < 0:
        raise ValueError("Booking amount cannot be negative")
    if departure_at - now < CANCELLATION_CUTOFF:
        return RefundQuote(
            False,
            0,
            total_amount_minor,
            "Cancellation is closed within two hours of departure",
        )
    fee = round(total_amount_minor * REFUND_FEE_RATE)
    return RefundQuote(
        True,
        total_amount_minor - fee,
        fee,
        "Refund approved after the cancellation fee",
    )


def promotion_order(entries: list[QueueEntry]) -> list[QueueEntry]:
    """Order RAC before waitlist, preserving FIFO within each queue."""
    return sorted(
        entries,
        key=lambda entry: (
            entry.queue_type != WaitlistType.RAC,
            entry.position,
            entry.created_at,
            entry.booking_id,
        ),
    )
