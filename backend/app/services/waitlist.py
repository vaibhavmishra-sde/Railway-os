"""Transactional persistence and promotion operations for RAC/waitlist entries."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.booking import WaitlistEntry, WaitlistStatus, WaitlistType


def enqueue_entry(
    session: Session,
    *,
    service_id: str,
    booking_id: str,
    seat_class: str,
    passenger_count: int,
    queue_type: WaitlistType,
) -> WaitlistEntry:
    if passenger_count < 1:
        raise ValueError("passenger_count must be at least one")
    position = (
        int(
            session.scalar(
                select(func.count(WaitlistEntry.id)).where(
                    WaitlistEntry.service_id == service_id,
                    WaitlistEntry.queue_type == queue_type,
                )
            )
            or 0
        )
        + 1
    )
    entry = WaitlistEntry(
        service_id=service_id,
        booking_id=booking_id,
        seat_class=seat_class,
        passenger_count=passenger_count,
        queue_type=queue_type,
        position=position,
    )
    session.add(entry)
    session.flush()
    return entry


def promote_next(
    session: Session, *, service_id: str, queue_type: WaitlistType
) -> WaitlistEntry | None:
    entry = session.scalar(
        select(WaitlistEntry)
        .where(
            WaitlistEntry.service_id == service_id,
            WaitlistEntry.queue_type == queue_type,
            WaitlistEntry.status == WaitlistStatus.QUEUED,
        )
        .order_by(WaitlistEntry.position, WaitlistEntry.created_at, WaitlistEntry.id)
        .with_for_update(skip_locked=True)
    )
    if entry is None:
        return None
    entry.status = WaitlistStatus.PROMOTED
    session.flush()
    return entry
