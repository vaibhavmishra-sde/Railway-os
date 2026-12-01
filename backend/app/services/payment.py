"""Simulated payment transitions and idempotency policy."""

import hashlib
import json
import re
from collections.abc import Mapping

from app.models.booking import PaymentAttemptStatus

IDEMPOTENCY_KEY_MAX_LENGTH = 100
_IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9._:-]+$")


class InvalidPaymentTransition(ValueError):
    """Raised when a payment attempt leaves its allowed state graph."""


class InvalidIdempotencyKey(ValueError):
    """Raised when a request key is missing or unsafe to persist."""


class IdempotencyConflict(ValueError):
    """Raised when a key is reused for a different payment request."""


_ALLOWED_PAYMENT_TRANSITIONS: dict[
    PaymentAttemptStatus, frozenset[PaymentAttemptStatus]
] = {
    PaymentAttemptStatus.CREATED: frozenset(
        {PaymentAttemptStatus.SUCCEEDED, PaymentAttemptStatus.FAILED}
    ),
    PaymentAttemptStatus.SUCCEEDED: frozenset(),
    PaymentAttemptStatus.FAILED: frozenset(),
}


def transition_payment(
    status: PaymentAttemptStatus, target: PaymentAttemptStatus
) -> PaymentAttemptStatus:
    """Validate a simulated payment transition; retries create new attempts."""
    if target not in _ALLOWED_PAYMENT_TRANSITIONS[status]:
        raise InvalidPaymentTransition(
            f"Cannot transition payment from {status} to {target}"
        )
    return target


def normalize_idempotency_key(value: str) -> str:
    """Normalize and validate a client-supplied idempotency key."""
    key = value.strip()
    if (
        not key
        or len(key) > IDEMPOTENCY_KEY_MAX_LENGTH
        or not _IDEMPOTENCY_KEY_PATTERN.fullmatch(key)
    ):
        raise InvalidIdempotencyKey("Idempotency key must be 1-100 safe characters")
    return key


def payment_request_fingerprint(payload: Mapping[str, object]) -> str:
    """Create a stable digest used to detect key reuse with changed input."""
    canonical = json.dumps(
        dict(payload), sort_keys=True, separators=(",", ":"), default=str
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def ensure_same_idempotent_request(
    stored_fingerprint: str, requested_fingerprint: str
) -> None:
    """Allow a replay only when the original request payload is identical."""
    if stored_fingerprint != requested_fingerprint:
        raise IdempotencyConflict(
            "Idempotency key was reused with different payment data"
        )
