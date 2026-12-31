from app.models.booking import WaitlistStatus, WaitlistType
from app.services.waitlist import enqueue_entry, promote_next


def test_waitlist_entries_receive_fifo_positions(db_session):
    first = enqueue_entry(
        db_session,
        service_id="service",
        booking_id="booking-1",
        seat_class="SLEEPER",
        passenger_count=1,
        queue_type=WaitlistType.RAC,
    )
    second = enqueue_entry(
        db_session,
        service_id="service",
        booking_id="booking-2",
        seat_class="SLEEPER",
        passenger_count=1,
        queue_type=WaitlistType.RAC,
    )
    assert (first.position, second.position) == (1, 2)


def test_promote_next_locks_and_promotes_only_queued_entry(db_session):
    enqueue_entry(
        db_session,
        service_id="service",
        booking_id="booking-1",
        seat_class="AC",
        passenger_count=1,
        queue_type=WaitlistType.WAITLIST,
    )
    promoted = promote_next(
        db_session, service_id="service", queue_type=WaitlistType.WAITLIST
    )
    assert promoted is not None
    assert promoted.status is WaitlistStatus.PROMOTED
    assert (
        promote_next(db_session, service_id="service", queue_type=WaitlistType.WAITLIST)
        is None
    )
