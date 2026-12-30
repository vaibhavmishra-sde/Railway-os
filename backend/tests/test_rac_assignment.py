from app.services.overflow import OverflowStatus, assign_overflow


def test_overflow_assigns_first_two_requests_to_rac():
    first = assign_overflow(rac_count=0, waitlist_count=0)
    second = assign_overflow(rac_count=1, waitlist_count=0)
    assert (first.status, first.position) == (OverflowStatus.RAC, 1)
    assert (second.status, second.position) == (OverflowStatus.RAC, 2)
