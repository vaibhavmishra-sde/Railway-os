# Day 61 — Simulated payment and idempotency policy

## Implementation

- `CREATED` payment attempts may finish as `SUCCEEDED` or `FAILED`.
- `SUCCEEDED` and `FAILED` are terminal; a retry creates a new attempt instead
  of mutating payment history.
- Idempotency keys are trimmed, limited to 100 safe characters, and stored on
  the booking with a SHA-256 request fingerprint.
- Replaying the same key with the same payload is safe; reusing it with changed
  payment data raises an idempotency conflict.
- The payment provider remains `SIMULATED`; no real charge is made.
- Migration `20261201_01` adds the request fingerprint column.

## Verification

```powershell
python -m pytest
alembic upgrade head
npm.cmd run build
npm.cmd run lint
```

The backend suite passes locally. Applying the migration requires the local
Docker PostgreSQL daemon to be running.
