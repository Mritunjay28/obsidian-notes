---
share: true
---

# Practical interview exercises

[[07 Projects/02 Projects|All projects]] · [[07 Projects/03 Project coverage and sources|Evidence and limits]]

Each exercise is a proposed change, test or hand calculation. Give yourself five minutes. State the invariant, write your solution, then predict a failure it would catch. SQL assumes conventional physical column names and named bind parameters. Check the actual schema before using it.

## AI Content Repurposer

### 1 · Trace a request with a real principal

- [ ] Draw the path for a successful history list, an expired token and a valid user reading another user's detail. Which tests must use the real filter? [[07 Projects/04 AI Content Repurposer#^a23|A23]] · [[07 Projects/04 AI Content Repurposer#^a29|A29]]

> [!answer]- Expected traces
> Use isolated users Alice and Bob with one saved draft each. Issue tokens with a test signing key and make requests through the actual security chain.
>
> 1. A valid Alice token establishes a principal before MVC. Her list contains her own ID and excludes Bob's. Assert the summary omits transcript and credentials.
> 2. An expired token establishes no identity. The protected request should receive 401 without running the history service.
> 3. A valid Alice token reaches detail lookup for Bob's row. Current runtime-exception handling suggests 500. A redesigned owner-scoped lookup should give the same 404 for a missing or inaccessible row. Repeat for DELETE and read Bob's row independently.
>
> Mocking the authenticated principal is useful for controller tests, but skips signature verification and user loading.

### 2 · Write a bounded history query

- [ ] Return only the next 20 summaries for the signed-in user. Two rows share a timestamp. Avoid an unstable page boundary. [[07 Projects/04 AI Content Repurposer#^a43|A43]] · [[07 Projects/04 AI Content Repurposer#^a44|A44]]

> [!answer]- SQL and invariant
> ```sql
> SELECT id, youtube_url, created_at
> FROM content_history
> WHERE user_id = :owner
>   AND (created_at < :last_time
>        OR (created_at = :last_time AND id < :last_id))
> ORDER BY created_at DESC, id DESC
> LIMIT 20;
> ```
> Derive owner from the authenticated principal. Omit the cursor condition on page one. Index `(user_id, created_at DESC, id DESC)` and inspect the plan. Return the last time and ID as the next cursor. Check two equal timestamps, a new insert between requests and a cursor from another user. The owner condition must always remain.

### 3 · Validate the model response

- [ ] Implement the final Java check after parsing model text. What else belongs before parsing? [[07 Projects/04 AI Content Repurposer#^a51|A51]] · [[07 Projects/04 AI Content Repurposer#^a53|A53]]

> [!answer]- Java example
> ```java
> static boolean present(String value) {
>     return value != null && !value.isBlank();
> }
> static boolean complete(GeneratedContentResponse draft) {
>     return draft != null
>         && present(draft.getTwitterThread())
>         && present(draft.getLinkedinPost())
>         && present(draft.getBlogSummary());
> }
> ```
> First reject a blank transcript. Then check the envelope, available candidates, content, parts and text. Parse against the expected schema. Apply the three checks above and any length policy. A complete object can still invent facts. Test a missing summary, a blocked candidate, malformed JSON, whitespace and a well-formed but incorrect claim. Failed validation must leave no successful draft row.

### 4 · Design a paid generation job

- [ ] The API times out after Gemini accepts the request. The same client retries. Draw the database states, worker behavior and owner checks. [[07 Projects/04 AI Content Repurposer#^a34|A34]] · [[07 Projects/04 AI Content Repurposer#^a57|A57]]

> [!answer]- State transitions
> Uniquely reserve `(owner_id, request_key)` with a request fingerprint in a short transaction. Identical repeats return that job and changed input under the same key yields conflict. Write a pending job before returning 202. Claim it with a conditional update and a lease. Persist a draft and completion together.
>
> If the provider outcome is unknown, check any provider receipt or supported idempotency facility before retrying. Local uniqueness can prevent a duplicate draft without preventing a second charge. Carry a verified owner ID into the job, recheck access at execution and restrict result retrieval. Avoid relying on the original request thread's security context.

## URL Shortening Service

### 5 · Resolve an insert race

- [ ] Two clients want `demo` at the same moment. Sketch the PostgreSQL operation and both client responses. [[07 Projects/05 URL Shortening Service#^u23|U23]] · [[07 Projects/05 URL Shortening Service#^u24|U24]]

> [!answer]- One winner
> ```sql
> INSERT INTO url_mapping
>     (short_code, original_url, expiry_at, created_at, click_count)
> VALUES (:code, :url, :expiry, CURRENT_TIMESTAMP, 0)
> ON CONFLICT (short_code) DO NOTHING
> RETURNING id, short_code;
> ```
> Require a real unique constraint on short_code. One returned row means allocation succeeded. Zero returned rows means a requested alias gets 409 or a generated candidate is retried within a limit. Do not overwrite a previously allocated destination. Verify one row after commit. Native SQL supplies creation time and initial count because it bypasses entity lifecycle behavior.

### 6 · Keep the destination and counter consistent

- [ ] Write a single statement for a valid redirect. Explain what happens for an expired link. [[07 Projects/05 URL Shortening Service#^u26|U26]] · [[07 Projects/05 URL Shortening Service#^u27|U27]]

> [!answer]- Atomic PostgreSQL update
> ```sql
> UPDATE url_mapping
> SET click_count = click_count + 1
> WHERE short_code = :code
>   AND (expiry_at IS NULL OR expiry_at > :cutoff)
> RETURNING original_url;
> ```
> Decide whether the cutoff means request time or decision time. Bind a trusted server time. Return 302 only after a successful commit. A zero-row result needs an existence check if 404 and 410 must differ. A second read can see concurrent cleanup, so choose a stable policy. A JDBC query that reads the returned row is one implementation option. A method returning only update count loses the destination.

### 7 · Test a refill boundary and a race

- [ ] Specify deterministic tests for two processes, one hot code and ten tokens. Avoid arbitrary sleeps. [[07 Projects/05 URL Shortening Service#^u35|U35]] · [[07 Projects/05 URL Shortening Service#^u39|U39]] · [[07 Projects/05 URL Shortening Service#^u54|U54]]

> [!answer]- Test plan
> 1. With a controllable time source consume ten tokens, verify the eleventh rejection and inspect the remaining wait. Advance across the two-minute refill and verify ten can succeed again.
> 2. Route the same client to two independent limiter instances. The present design permits two full budgets. A coordinated design should admit ten total under the same window.
> 3. Start a mapping at 41. Coordinate two transactions so both old readers see 41 before either writes. A lost update leaves 42. With the atomic statement, release both workers before the update and verify 43 from a fresh connection. Also test zero increments for expired links.

### 8 · Plan for a viral redirect

- [ ] A single alias receives 2,000 requests per second. Redis has a 99% hit rate. How many database operations remain? [[07 Projects/05 URL Shortening Service#^u44|U44]] · [[07 Projects/05 URL Shortening Service#^u45|U45]]

> [!answer]- Estimate and design decision
> About 20 lookups per second miss the cache. A separate synchronous database increment per click still means 2,000 update attempts per second on the same row. The hit ratio alone does not solve write contention. At two-second aggregation intervals a single aggregator could flush roughly 4,000 clicks at once. Define how duplicates, a crashed worker, stale stats and expiration are handled. Verify p95 redirect time and accepted event count independently.

## Financial Risk Engine

### 9 · Calculate a borderline decision

- [ ] For a macro event, use sentiment 0.40, severity 0.80, NEWS weight 1 and confidence 0.60. Repeat with TWITTER at 0.70. [[07 Projects/06 Financial Risk Engine#^r18|R18]] · [[07 Projects/06 Financial Risk Engine#^r21|R21]]

> [!answer]- Python scoring path
> The modifier is 0.85 + 0.15 × 0.60 = 0.94. NEWS gives (1.4 + 2.8 + 3.0) × 0.94 = 6.768, rounded to 7. TWITTER gives (1.4 + 2.8 + 2.1) × 0.94 = 5.922, rounded to 6. Only NEWS reaches the default threshold. Separately test an already-scored SYSTEM input at 9. Java skips automatic execution. Changing the source weight and excluding a source are distinct decisions.

### 10 · Rebuild the slide result

- [ ] Derive derivative P&L from the four sample positions and reconcile total loss. Then compute the proxy estimate at 95%. [[07 Projects/06 Financial Risk Engine#^r41|R41]] · [[07 Projects/06 Financial Risk Engine#^r42|R42]] · [[07 Projects/06 Financial Risk Engine#^r43|R43]]

> [!answer]- All figures in millions
> Index futures 75 × −12% = −9. FX forward 40 × −5% = −2. Oil swap 35 × +15% = +5.25. The EUR-denominated CDS enters the currency branch first, giving 30 × −5% = −1.5. Total derivatives = −7.25.
>
> Add bonds −28.55829, loans −7.755 and equities −11.874. Total ≈ −55.43729 on 585. The engine rounds the change to −9.48% before using 1.645 × (0.0948 × 0.40 + 0.015) × 585 ≈ 50.93. A regression test can lock down current behavior while a separate review challenges the assumptions.

### 11 · Fix filtering and pagination

- [ ] Return page two of NEWS credit events with impact at least 7. What does the current service do? [[07 Projects/06 Financial Risk Engine#^r54|R54]] · [[07 Projects/06 Financial Risk Engine#^r60|R60]]

> [!answer]- Query and counterexample
> ```sql
> SELECT id, event_type, source, impact_score, "timestamp"
> FROM risk_signals
> WHERE event_type = :event
>   AND source = :source
>   AND impact_score >= :minimum
> ORDER BY "timestamp" DESC, id DESC
> LIMIT 20 OFFSET 20;
> ```
> Bind CREDIT_EVENT, NEWS and 7. Page index one is page two. Compose optional filters using one predicate builder. Reuse the predicates in the count query. With 23 matching rows plus one low-impact credit event from another source, page two should return three rows and total 23. The current event branch can include all 24. Ensure the frontend actually requests the new page.

### 12 · Prove whether a failed run was saved

- [ ] A service returns a failure message inside a transaction. Design a test that distinguishes a saved signal from a successful stress run. [[07 Projects/06 Financial Risk Engine#^r49|R49]] · [[07 Projects/06 Financial Risk Engine#^r51|R51]] · [[07 Projects/06 Financial Risk Engine#^r52|R52]]

> [!answer]- Observe the commit boundary
> Use an isolated test database with seeding controlled. Supply a deterministic score of 8 and an empty portfolio. Call the real proxied orchestrator and stress service without a wrapping test transaction. Record any exception at method return. From a fresh transaction count the matching signals, results and details. The inner unchecked exception can mark the outer transaction rollback-only even after a catch.
>
> For a redesigned durable workflow expect a saved failure state, zero completed runs and one successful result after a controlled retry. In a separate successful case compare immediate versus reloaded sector totals. Reconstructing them requires historical sector data.

## Debrief

For any failed exercise, record the original prediction, the first incorrect assumption and the smallest test that distinguishes the alternatives. Repeat the explanation without opening the answer.

[[07 Projects/02 Projects|Back to the project index]]
