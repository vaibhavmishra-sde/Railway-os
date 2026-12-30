# Day 078 cancellation and promotion policy

RailwayOS uses deterministic simulated rules until a carrier-specific commercial policy is configured.

## Cancellation and refund

- A passenger may request cancellation until two hours before scheduled departure.
- Cancellations inside the two-hour cutoff are not refundable in the simulation.
- Approved refunds deduct a 10% cancellation fee from the booking total.
- The policy returns a quote before any booking, inventory, or payment state is mutated.
- Negative amounts are rejected as invalid domain input.

## RAC and waitlist promotion

- RAC entries are promoted before ordinary waitlist entries.
- Within each queue, lower position wins.
- Equal positions retain creation-time order, with booking ID as a deterministic final tie-breaker.
- Promotion is a later transaction concern; Day 78 defines ordering only. Day 79–81 will implement cancellation, inventory release, and promotion persistence.
