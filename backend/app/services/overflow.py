"""Deterministic RAC and waitlist assignment for sold-out booking requests."""

from dataclasses import dataclass
from enum import StrEnum


class OverflowStatus(StrEnum):
    RAC = "RAC"
    WAITLIST = "WAITLIST"


@dataclass(frozen=True)
class OverflowAssignment:
    status: OverflowStatus
    position: int


RAC_CAPACITY_PER_SERVICE = 2


def assign_overflow(
    *, rac_count: int, waitlist_count: int, rac_capacity: int = RAC_CAPACITY_PER_SERVICE
) -> OverflowAssignment:
    """Assign the next overflow request to RAC first, then ordinary waitlist."""
    if min(rac_count, waitlist_count, rac_capacity) < 0:
        raise ValueError("Queue counts and capacity cannot be negative")
    if rac_count < rac_capacity:
        return OverflowAssignment(OverflowStatus.RAC, rac_count + 1)
    return OverflowAssignment(OverflowStatus.WAITLIST, waitlist_count + 1)
