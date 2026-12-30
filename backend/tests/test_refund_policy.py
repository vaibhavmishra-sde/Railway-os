from datetime import UTC, datetime, timedelta

import pytest

from app.services.cancellation_policy import refund_quote


def test_refund_quote_applies_ten_percent_fee_outside_cutoff():
    now = datetime(2026, 12, 30, 10, tzinfo=UTC)
    quote = refund_quote(
        total_amount_minor=1_000, departure_at=now + timedelta(hours=3), now=now
    )
    assert quote.eligible is True
    assert quote.refundable_amount_minor == 900
    assert quote.fee_amount_minor == 100


def test_refund_is_closed_within_two_hours():
    now = datetime(2026, 12, 30, 10, tzinfo=UTC)
    quote = refund_quote(
        total_amount_minor=1_000,
        departure_at=now + timedelta(hours=2),
        now=now + timedelta(minutes=1),
    )
    assert quote.eligible is False
    assert quote.refundable_amount_minor == 0


def test_refund_rejects_negative_amount():
    now = datetime.now(UTC)
    with pytest.raises(ValueError, match="cannot be negative"):
        refund_quote(
            total_amount_minor=-1, departure_at=now + timedelta(days=1), now=now
        )
