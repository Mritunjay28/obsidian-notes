---
share: true
---

> [!note] ==Added== · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Low-level design in one sitting
Start with [[02 LLDDesign Pattern Boss sheet.pdf|02 LLDDesign Pattern Boss sheet.pdf]]. A customer reserves one available slot and can cancel once. Two clients can race. Payment is an optional follow-up. Sketch the state transitions before selecting patterns.

| Component | Responsibility | Contract to test |
|---|---|---|
| Slot | Enforce capacity | Remaining stays between zero and capacity |
| Reservation | Pending → confirmed or cancelled, confirmed → cancelled | Cancel twice releases once. A late confirmation cannot revive a cancelled booking |
| BookingService | Authorize, deduplicate, coordinate the transaction | Same key and input replay the same ID |
| SlotRepository | Atomically reserve or return unavailable | Two concurrent attempts on the last seat have one winner |
| PaymentPort | Abstract provider calls | Timeout is an unknown result, reconciled by provider reference |

Use composition to inject the payment adapter. A pricing Strategy earns its place when pricing actually varies. A single factory method that chooses a concrete type is not necessarily the GoF Factory Method pattern. A singleton in one JVM cannot coordinate multiple instances. Apply [[SOLID for bookings and payments|SOLID for bookings and payments]] and write a test that initially fails before adding cancellation.

## High-level design
Begin with a client, one stateless application and one transactional database. Add an index for owner history before considering a replica. Use [[05 SpringBoot/02 API contract and persistence lab|API contract and persistence lab]] for the write path. Route immediate post-write reads to the primary if replica lag violates expectations. Decide what can be stale. Keep authorization checks independent of cached content.

### Throughput and storage
Assume 120,000 daily users × 5 lookups = 600,000/day ≈ 6.94/s average. An assumed 10× peak gives 69.4/s. At 0.2 s **mean** response time in steady state at that rate, average in-flight requests ≈ 14. This does not set a safe pool size. Include headroom and measure queueing. At 20,000 reservations/day × 500 bytes × 365 days, raw storage is 3.65 GB decimal per year. Three copies give 10.95 GB before indexes, logs and backups.

### Failure drills
- Commit succeeds, response disappears. Reuse the idempotency key and return the stored outcome. Separate business retries from transport retries.
- Database commits while the broker is down. Persist the outbox in the same commit. Track oldest unpublished event, retries and dead letters. Consumers deduplicate transactionally before applying a side effect.
- One hot slot overwhelms a shard. Hashing slot ID distributes different slots but keeps the same hot one together. Shed excess work early. Use a waiting room or bounded queue. Never answer a write from stale availability.
- A region fails. State the maximum tolerable data loss (RPO) and time to recovery (RTO). Check backup restoration, capacity and protection against two simultaneous writers before switching traffic.

**Revision** — draw the original small system in five minutes. Add one component at a time and name the metric that justifies it, the new failure it introduces and how to test recovery.

