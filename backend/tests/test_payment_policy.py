import pytest

from app.models.booking import PaymentAttemptStatus
from app.services.payment import (
    IdempotencyConflict,
    InvalidIdempotencyKey,
    InvalidPaymentTransition,
    ensure_same_idempotent_request,
    normalize_idempotency_key,
    payment_request_fingerprint,
    transition_payment,
)


def test_simulated_payment_can_succeed_or_fail_but_terminal_states_are_final():
    assert (
        transition_payment(PaymentAttemptStatus.CREATED, PaymentAttemptStatus.SUCCEEDED)
        is PaymentAttemptStatus.SUCCEEDED
    )
    assert (
        transition_payment(PaymentAttemptStatus.CREATED, PaymentAttemptStatus.FAILED)
        is PaymentAttemptStatus.FAILED
    )
    with pytest.raises(InvalidPaymentTransition):
        transition_payment(PaymentAttemptStatus.SUCCEEDED, PaymentAttemptStatus.CREATED)


def test_idempotency_key_is_normalized_and_rejects_unsafe_values():
    assert normalize_idempotency_key("  checkout-123 ") == "checkout-123"
    with pytest.raises(InvalidIdempotencyKey):
        normalize_idempotency_key("key with spaces")
    with pytest.raises(InvalidIdempotencyKey):
        normalize_idempotency_key("")


def test_same_payment_payload_has_stable_fingerprint():
    payload = {"booking_id": "booking-1", "amount_minor": 12500, "currency": "INR"}
    assert payment_request_fingerprint(payload) == payment_request_fingerprint(
        dict(reversed(list(payload.items())))
    )


def test_idempotency_replay_rejects_changed_payload():
    fingerprint = payment_request_fingerprint({"amount_minor": 100})
    with pytest.raises(IdempotencyConflict):
        ensure_same_idempotent_request(
            fingerprint, payment_request_fingerprint({"amount_minor": 200})
        )
