---
share: true
---

> [!note] ==Added== · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## One feature across all three phases
Build a reservation endpoint with authenticated customers, slots and reservations. This is a practice design. Keep it separate from claims about the three résumé projects.

| Request | Contract | Failure check |
|---|---|---|
| POST /reservations with slotId and request ID | 201, Location and a response DTO on first creation | 400 malformed input, 409 sold out or conflicting key reuse |
| GET /reservations/{id} | 200 for owner or authorized staff | 401 missing/invalid login, 403 denied or consistent 404 to hide existence |
| GET /reservations?after=…&limit=20 | Scope by caller, order by createdAt then id | Reject bad cursor and cap size |
| DELETE /reservations/{id} | 204 after cancellation | A repeat must not restore a second seat |

GET is safe. PUT normally replaces a resource and is idempotent. PATCH depends on the operation. POST retries need explicit deduplication. Idempotence concerns the resulting effect, so a repeat may return a different status.

### MVC boundary
Use a request DTO with a required positive slotId. Never bind owner, roles or price from it. Validate syntax at the controller, load the principal and enforce business permissions in the service. Map known domain exceptions in controller advice to stable error codes with request IDs. Avoid returning SQL, stack traces and credentials. A missing required bean normally fails when the context creates the consumer. A request exception can fail one request without stopping the service.

### Transaction boundary
1. Invoke a public transactional service method through its Spring proxy. A call through this within the same object bypasses the usual proxy advice. Default rollback covers unchecked exceptions and errors. Configure checked exceptions intentionally. Catching a failure and returning normally can allow a commit.
2. Bind the request ID to the authenticated caller and a fingerprint of validated inputs. Enforce uniqueness on (owner_id, request_id). Replay the saved response for an identical retry. Reject changed input. Handle a concurrent duplicate after the failed transaction rolls back, using a fresh transaction to read the winner.
3. Perform the guarded decrement in [[02 DBMS/01 DBMS/00 Database practice and learning order|Database practice and learning order]]. Insert a reservation pointing to the managed slot on the owning side. Keep both sides synchronized if bidirectional. Flush before testing constraints. A returned ID alone does not prove commit.
4. Avoid sending email while holding a database lock. Write an outbox event in the transaction. A worker publishes after commit. Duplicate delivery remains possible. Deduplicate by event ID and test a crash after sending but before acknowledgment.

### Measure the query
List 20 reservations then access each distinct customer lazily. A cold context can issue 1+20 selects. Record SQL counts with a cleared persistence context. Compare a DTO projection, a to-one fetch join and a batch fetch. A collection fetch can multiply rows and break efficient pagination. Page parent IDs first, then load related data and restore order. For descending pages use `(created_at < :time OR (created_at = :time AND id < :id))` within the owner filter. Index (owner_id, created_at, id). Test equal timestamps and a new insert between pages.

### Authentication and authorization
With browser sessions, secure cookies and CSRF protection solve different problems. CORS controls browser cross-origin access. Check resource ownership even with valid roles. For bearer tokens verify the signature using configured trust and permitted algorithms, then issuer, audience and time bounds. A signed token's payload is readable. Plan expiry, revocation and key rotation. Use TLS, avoid URL tokens and redact logs. Use a maintained adaptive password encoder with per-password salts and tuned costs. Never store recoverable plaintext passwords.

Read [Spring transaction semantics](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html), [entity persistence](https://docs.spring.io/spring-data/jpa/reference/jpa/entity-persistence.html), [Spring CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html), [OWASP REST guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) and [password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).

