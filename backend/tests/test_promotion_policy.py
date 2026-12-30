from datetime import UTC, datetime

from app.services.cancellation_policy import QueueEntry, WaitlistType, promotion_order


def test_promotion_prioritizes_rac_then_fifo_waitlist():
    created = datetime(2026, 12, 30, tzinfo=UTC)
    entries = [
        QueueEntry("wl-1", WaitlistType.WAITLIST, 1, created),
        QueueEntry("rac-2", WaitlistType.RAC, 2, created),
        QueueEntry("rac-1", WaitlistType.RAC, 1, created),
    ]
    assert [entry.booking_id for entry in promotion_order(entries)] == [
        "rac-1",
        "rac-2",
        "wl-1",
    ]
