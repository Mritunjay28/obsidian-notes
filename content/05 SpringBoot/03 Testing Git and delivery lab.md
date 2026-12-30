---
share: true
---

> [!note] ==Added== · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Test the same feature at four levels
Use [[05 SpringBoot/02 API contract and persistence lab|API contract and persistence lab]] as the specification. The following JUnit Jupiter and Mockito example assumes an injected SlotRepository and ReservationService. Adapt the names to the practice application.

```java
@ExtendWith(MockitoExtension.class)
class ReservationServiceTest {
    @Mock SlotRepository slots;
    @Mock ReservationRepository reservations;
    @InjectMocks ReservationService service;

    @Test void soldOutDoesNotWriteReservation() {
        when(slots.tryDecrement(7L)).thenReturn(0);
        assertThrows(SoldOut.class, () -> service.reserve(42L, 7L, "req-1"));
        verify(reservations, never()).save(any());
    }
}
```

1. Unit test the successful reservation, missing slot, sold out and retry separately. A mocked decrement checks branching only. Prefer state assertions over verifying incidental internal calls.
2. MVC slice with MockMvc and the actual security rules. Send malformed JSON and missing fields with a valid identity and CSRF token if required. Expect 400. Repeat without authentication, with another user's ID and with the owner. Test the response omits internal fields. A 403 from the filter chain can mask a validation test.
3. Repository test with a disposable instance of the target database, for example Testcontainers. Apply migrations, persist, flush and clear before reading. Verify uniqueness, ordering, foreign keys and SQL count. In-memory SQL dialects can hide failures.
4. Full service test with two independent transactions competing for one seat. Synchronize their start, bound waiting time, collect both results and query final state from a third transaction. Inject a failure after decrement. Confirm rollback. Send the same request ID twice and confirm a single booking.

## From local change to release
- Start from a clean feature branch. Inspect `git status`, `git diff` and `git diff --staged`. Stage named files and commit one behavior with its tests. Explain the bug, expected result, test evidence and migration risk in the PR. Resolve conflicts by checking both intentions and rerunning tests. Revert a shared bad commit with a new inverse commit.
- Read the build file before choosing a wrapper. On Windows use `.\mvnw.cmd clean verify` or `.\gradlew.bat clean build` for a matching project. Maven proceeds through compile, test, package and verify. Confirm integration tests actually ran by reading the reports. Pin the JDK and dependencies and keep credentials outside Git and image layers.
- CI on a clean checkout should compile, run unit and integration tests, check migrations against an empty and previous schema, then publish the tested artifact identified by commit. A skipped suite is a gap. Keep deployment approval distinct from PR checks.
- For an executable JAR, build in one stage and copy only the artifact into a compatible runtime image. Run as a non-root user. Configure port and database at runtime. A container's localhost is itself. Use the database service name on the shared network and persist database state outside the disposable container.
- Deploy to staging. Readiness controls traffic, liveness detects a wedged instance. Smoke-test one permitted and one denied call. Track request rate, error rate, p95 latency, DB pool waits and queue age. Correlate structured logs by request ID without tokens or personal data. Compare against baseline and roll back if regressions appear.
- Practise an additive migration. Add a nullable column, deploy compatible readers/writers, backfill in bounded batches and verify. Enforce constraints and remove old fields only after older binaries retire. Rolling back a binary cannot restore dropped data.

**Evidence to keep** — commit, JDK, build command, passing and skipped counts, one failure reproduced before the fix, redacted logs and rollback outcome. This is a rehearsal checklist. No project build or deployment is claimed.

