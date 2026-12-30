# Day 080 RAC and waitlist assignment

When confirmed inventory is full, RailwayOS assigns overflow requests in a deterministic order:

- The first two overflow requests receive RAC positions 1 and 2.
- Later requests receive ordinary waitlist positions.
- RAC and waitlist positions are one-based and independently counted.
- Negative queue counts or capacity are invalid input.
- Day 80 implements the assignment rule. Day 81 will persist the queue and promote the next eligible entry after a cancellation.
