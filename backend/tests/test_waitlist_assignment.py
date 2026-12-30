import pytest

from app.services.overflow import OverflowStatus, assign_overflow


def test_overflow_moves_to_waitlist_after_rac_capacity():
    assignment = assign_overflow(rac_count=2, waitlist_count=3)
    assert (assignment.status, assignment.position) == (OverflowStatus.WAITLIST, 4)


def test_overflow_rejects_negative_queue_counts():
    with pytest.raises(ValueError, match="cannot be negative"):
        assign_overflow(rac_count=-1, waitlist_count=0)
