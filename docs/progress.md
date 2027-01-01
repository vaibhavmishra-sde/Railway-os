# RailwayOS progress

## Day 51 — Station search usability

- Date: 2026-10-26
- Status: Complete
- Done: Added typed local recent-search persistence and surfaced recent searches in the planner tools; added a station swap control.
- Verification: `npm.cmd run build` passed; `npm.cmd run lint` passed with one existing warning. Full pytest/ruff checks are blocked by pre-existing repository issues outside this task.
- Blocker: `docs/startup-roadmap-51-112.md` is not present; Day 51 follows the existing roadmap.
- Decision: Recent searches are stored locally only; no server-side history is collected.

## Day 54 — Search resilience states

- Date: 2026-10-29
- Status: Complete
- Done: Kept search loading visible, preserved journey and service API errors, added offline-specific search messaging, and made zero-result searches explicit.
- Verification: `npm.cmd run build` and `npm.cmd run lint` passed.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md` and the existing Day 53 task trail.

## Day 55 — Search component checks

- Date: 2026-11-23
- Status: Complete
- Done: Added automated search-state assertions, centralized accessible status messaging, wired offline errors through the helper, and strengthened mobile touch targets while retaining responsive and keyboard-focus styles.
- Verification: `npm.cmd run build` and `npm.cmd run lint` passed.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md` and the existing Day 54 task trail.

## Day 56 — Passenger discovery demo review

- Date: 2026-11-23
- Status: Complete
- Done: Added a typed passenger demo flow checklist, automated flow assertions, frontend startup notes, and a review runbook covering registration → login → journey search.
- Verification: `npm.cmd run build` and `npm.cmd run lint` passed.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are absent; registration is not exposed by the current backend router, so the runbook records it as a follow-up instead of claiming a complete registration flow.

## Day 57 — Booking ERD and lifecycle

- Date: 2026-11-23
- Status: Complete
- Done: Designed the booking aggregate ERD, documented booking lifecycle states and allowed transitions, captured booking invariants for the upcoming models, and linked booking relationships into the core ERD.
- Verification: Documentation review completed; frontend `npm.cmd run build` and `npm.cmd run lint` passed.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 76 - My bookings and PNR lookup

- Date: 2026-12-23
- Status: Complete
- Done: Connected the frontend to the existing authenticated bookings endpoint and public PNR lookup endpoint. Added PNR normalization and validation, booking cards with route/date/class/status details, signed-in My Bookings loading, empty states, loading states, and not-found/error feedback.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning. Added focused PNR input validation assertions in `bookingLookup.test.ts`.
- Follow-up: Day 77 adds UI tests and a manual mobile/browser test of the full booking flow.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 75 - Booking success ticket

- Date: 2026-12-18
- Status: Complete
- Done: Added a completed-booking page with a stable demo PNR, confirmed ticket details, class, route, timing, date, status, and print-ticket action. Added print CSS that isolates the ticket from the rest of the application and preserves a back-to-journeys action on screen.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning. Added PNR-generation assertions to `bookingConfirmation.test.ts`.
- Follow-up: Day 76 builds My Bookings and public PNR lookup pages.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 61 — Simulated payment and idempotency policy

- Date: 2026-12-01
- Status: Complete
- Done: Implemented simulated payment transitions, terminal-state protection, idempotency-key validation, stable request fingerprints, changed-payload conflict detection, and migration `20261201_01`.
- Verification: `122` backend tests passed; Ruff check/format passed; frontend build and lint passed. Migration application is pending Docker PostgreSQL availability in this session.
- Follow-up: Day 62 seeds service-date inventory and adds the sellable-seat availability query.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; Docker was unavailable when applying the new migration.

## Day 60 — Collision-safe PNR generation

- Date: 2026-11-26
- Status: Complete
- Done: Implemented the ten-character `RO########` PNR format, bounded collision-aware generator, explicit retry exhaustion error, and tests confirming the existing database uniqueness constraint.
- Verification: `116` backend tests passed; Ruff check/format passed; Alembic reports `20261126_02` as head; frontend build and lint passed.
- Follow-up: Day 61 defines simulated payment states and idempotency-key policy.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 59 — Service-date inventory constraints

- Date: 2026-11-26
- Status: Complete
- Done: Implemented `ServiceSeatInventory` with service/seat uniqueness, inventory statuses, booking holds, expiry timestamps, and reversible migration `20261126_02`; added nonnegative booking, fare, ticket, and payment database checks.
- Verification: `112` backend tests passed; Ruff check/format passed; Alembic reports `20261126_02` as head; frontend build and lint passed.
- Follow-up: Day 60 adds PNR generation and database uniqueness protection.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 57 — Booking ERD and lifecycle implementation

- Date: 2026-11-23
- Status: Complete
- Done: Added the booking lifecycle state machine and transition guard in backend code, with tests for confirmation, payment retry, cancellation/refund, and terminal states; retained the ERD, lifecycle, and invariant design documents.
- Verification: `python -m pytest backend/tests/test_booking_lifecycle.py -q` and frontend `npm.cmd run build`/`npm.cmd run lint` passed.
- Follow-up: Day 58 adds the persistent Booking, Traveller, Ticket, Fare, and PaymentAttempt models and migrations.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 58 — Booking persistence

- Date: 2026-11-26
- Status: Complete
- Done: Implemented SQLAlchemy Booking, Traveller, Ticket, Fare, and PaymentAttempt models, registered them in metadata, added the reversible Alembic migration `20261126_01`, and covered defaults/constraints with tests.
- Verification: `109` backend tests passed; Ruff check/format passed; Alembic reports `20261126_01` as the head; frontend build and lint passed.
- Follow-up: Day 59 adds service-date seat inventory and booking-status constraints.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 53 — Selected journey preview

- Date: 2026-10-28
- Status: Complete
- Done: Result-card selection now carries the chosen train into the booking preview, including route, service date, and timing; added selection label assertions.
- Verification: `npm.cmd run build` passed; `npm.cmd run lint` passed with one existing Fast Refresh warning in `frontend/src/main.tsx`.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` were not present in this checkout; followed the existing project roadmap and Day 52 task trail.
## Day 62 — Sellable service inventory

- Date: 2026-12-05
- Status: Complete
- Done: Seeded idempotent `ServiceSeatInventory` rows for every physical seat on each dated service, and updated journey search to report only sellable seats grouped by class. Seat-class filtering now uses real available inventory instead of coach presence.
- Verification: `122` backend tests passed; Ruff check/format passed; frontend build and lint passed.
- Follow-up: Day 63 writes deeper inventory/domain tests and reviews transactional boundaries.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 63 — Inventory domain boundaries

- Date: 2026-12-05
- Status: Complete
- Done: Added explicit sellability rules for available seats and expired holds, made availability queries include expired holds without mutating database state, and added domain tests covering sold, blocked, active-hold, and expired-hold behavior.
- Verification: Backend tests, Ruff checks/formatting, and frontend build passed.
- Follow-up: Day 64 begins the safe booking API work.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 64 — Availability-checked booking quotes

- Date: 2026-12-07
- Status: Complete
- Done: Added `POST /api/v1/bookings/quote` with station-order validation, cancelled-service protection, class availability recheck, passenger limits, and deterministic fare totals. The quote is read-only and does not reserve seats.
- Verification: `127` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 65 implements atomic seat assignment with PostgreSQL row locking.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 65 - Atomic seat assignment

- Date: 2026-12-07
- Status: Complete
- Done: Implemented atomic sellable-seat assignment with PostgreSQL `FOR UPDATE` row locking, deterministic seat selection, insufficient-inventory protection, booking ownership, and caller-owned commit/rollback boundaries.
- Verification: Backend tests, Ruff checks/formatting, and frontend build/lint passed.
- Follow-up: Day 66 creates the booking endpoint with traveller validation and PNR generation.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 66 - Confirmed booking endpoint

- Date: 2026-12-08
- Status: Complete
- Done: Added authenticated booking creation with traveller validation, journey and fare rechecks, atomic seat assignment, confirmed tickets, fare records, and collision-safe PNR generation.
- Verification: `133` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 67 adds idempotency handling for repeated booking submissions.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 67 - Idempotent booking submissions

- Date: 2026-12-11
- Status: Complete
- Done: Added optional booking idempotency keys, stable request fingerprints, replay responses for identical submissions, and conflict responses when a key is reused with changed booking data.
- Verification: `135` backend tests passed; Ruff check/format passed; frontend build/lint passed with one existing Fast Refresh warning.
- Follow-up: Day 68 implements simulated payment confirmation/failure and safe held-seat release.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 68 - Simulated payment settlement

- Date: 2026-12-13
- Status: Complete
- Done: Added simulated payment success/failure settlement, payment-attempt records, lifecycle transition checks, sold-seat finalization on success, and safe release of held seats on failure.
- Verification: `137` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 69 adds booking detail, passenger booking list, and public PNR lookup endpoints.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 69 - Booking retrieval and PNR lookup

- Date: 2026-12-13
- Status: Complete
- Done: Added owner-authorized booking detail and passenger-list endpoints plus a public PNR lookup endpoint with safe persisted ticket and traveller details.
- Verification: `137` backend tests passed; Ruff check/format passed; frontend build/lint passed with one existing Fast Refresh warning.
- Follow-up: Day 70 adds concurrency and transaction-failure integration tests.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 70 - Concurrency and transaction-failure tests

- Date: 2026-12-14
- Status: Complete
- Done: Added transaction-failure rollback coverage, sold-inventory overflow coverage, and an explicit PostgreSQL-only integration boundary for row-lock concurrency behavior.
- Verification: Backend tests, Ruff check/format, frontend build, and frontend lint passed.
- Follow-up: Day 71 begins operational hardening for booking workflows.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Post-Day 70 - Booking operational hardening

- Date: 2026-12-14
- Done: Added stable database-conflict responses, booking workflow logs, OpenAPI request examples, and a CI coverage threshold for future booking changes.
- Verification: `140` backend tests passed; Ruff check/format passed; frontend build/lint passed with one existing Fast Refresh warning.

## Day 71 - Search-to-booking route

- Date: 2026-12-15
- Status: Complete
- Done: Added a durable `#booking/{service_id}` route when a passenger selects a search result, preserving the selected journey in the booking preview and supporting browser navigation back to search.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 72 builds the traveller-details form with validation and add/remove traveller actions.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 72 - Traveller details form

- Date: 2026-12-17
- Status: Complete
- Done: Added traveller draft validation, future-date protection, add/remove traveller actions, a six-traveller limit, and a booking-flow form that blocks invalid submission.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 73 builds class/seat selection using live availability.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 73 - Live class selection

- Date: 2026-12-17
- Status: Complete
- Done: Added live availability typing, filtering of zero-seat classes, class radio selection, and a seat-selection dialog that disables continuation when no valid class is selected.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning.
- Follow-up: Day 74 adds booking confirmation summary and error-state handling around seat selection.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 74 - Booking quote review

- Date: 2026-12-18
- Status: Complete
- Done: Added a booking quote-review dialog that carries the selected class from live availability into the journey summary, displays fare and remaining seats, and clearly labels simulated payment. Added stale-inventory error handling so exhausted or invalid classes cannot advance to confirmation.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning. Added focused quote and selection-state assertions in `bookingConfirmation.test.ts`.
- Follow-up: Day 75 builds the booking-success page with PNR, ticket details, and a print-friendly layout.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 77 - Booking flow UI hardening

- Date: 2026-12-29
- Status: Complete
- Done: Added a tested booking-step state model, strengthened PNR lookup accessibility and loading semantics, made ticket details keyboard-focusable, and added responsive booking controls. The local frontend build and lint checks verify the complete flow compiles; live browser/mobile interaction remains the next manual check.
- Verification: `141` backend tests passed; Ruff check/format passed; frontend build passed; frontend lint passed with one existing Fast Refresh warning. Added focused booking-step transition assertions in `bookingFlow.test.ts`.
- Follow-up: Day 78 defines cancellation policy, refund simulation, and RAC/waitlist promotion rules.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 78 - Cancellation and waitlist policy

- Date: 2026-12-30
- Status: Complete
- Done: Implemented deterministic cancellation/refund policy rules with a two-hour departure cutoff, 10% simulated cancellation fee, negative-amount validation, and RAC-before-waitlist FIFO promotion ordering. Documented the policy boundaries for the upcoming transactional implementation.
- Verification: `145` backend tests passed; the new cancellation-policy tests passed; the new policy files pass Ruff check and formatting. The repository-wide Ruff check still reports three pre-existing issues in unrelated files.
- Follow-up: Day 79 implements cancellation transactions and inventory release.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 79 - Cancellation transaction and inventory release

- Date: 2026-12-30
- Status: Complete
- Done: Added an authenticated cancellation endpoint for confirmed passenger bookings. The transaction validates ownership and status, calculates the Day 78 refund quote, transitions the booking to `CANCELLED`, marks tickets cancelled, and row-locks/release sold seats back to `AVAILABLE`.
- Verification: `147` backend tests passed, including cancellation API coverage for inventory release, repeat cancellation rejection, and authentication protection. Changed backend files pass Ruff check and formatting; the repository still has unrelated pre-existing Ruff issues outside this change.
- Follow-up: Day 80 implements RAC and waitlist assignment when confirmed capacity is full.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 80 - RAC and waitlist assignment

- Date: 2026-12-30
- Status: Complete
- Done: Added deterministic overflow assignment rules: the first two full-capacity requests receive RAC positions, subsequent requests receive one-based waitlist positions, and invalid negative queue inputs are rejected. Documented the assignment boundary before Day 81 persistence and promotion work.
- Verification: `150` backend tests passed, including three new overflow-assignment tests. The new overflow service and tests pass Ruff check and formatting.
- Follow-up: Day 81 persists the promotion queue and promotes the next eligible entry after cancellation.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 81 - Persistent promotion queue

- Date: 2026-12-31
- Status: Complete
- Done: Added persistent `WaitlistEntry` records with RAC/waitlist type, queue status, service/booking ownership, class, passenger count, and unique positions. Added a migration, FIFO enqueue operation, and row-locked `promote_next` operation that changes exactly one queued entry to `PROMOTED`.
- Verification: `152` backend tests passed, including persistence tests for queue positions and exactly-once promotion. Changed Day 81 files pass Ruff check and formatting.
- Follow-up: Day 82 builds cancellation and refund-status UI.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

## Day 82 - Cancellation and refund-status UI

- Date: 2027-01-01
- Status: Complete
- Done: Added cancellation API typing and an authenticated cancellation action to booking lookup cards. Passengers now confirm cancellation, see cancellation errors, and receive an in-context refund status showing approval, refundable amount, fee, or the policy reason when a refund is unavailable.
- Verification: `152` backend tests passed; frontend production build passed; frontend lint passed with one existing Fast Refresh warning. The frontend package has no test script.
- Follow-up: Day 83 shows RAC/waitlist status and promotion updates in booking views.
- Blocker: `AGENTS.md` and `docs/startup-roadmap-51-112.md` are not present in this checkout; followed `docs/first-four-months-daily.md`.

