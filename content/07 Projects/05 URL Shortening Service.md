---
share: true
---

# URL Shortening Service

[[07 Projects/02 Projects|All projects]] · [[07 Projects/07 Practical interview exercises|Whiteboard exercises]] · [GitHub snapshot](https://github.com/Mritunjay28/URL_Shortner/tree/7bffcf91d8403487bb471462b7bf1ebc151a8239)

**Create an alias → resolve it → check expiry → record a click → redirect**

[[#Basic interview questions|20 basic questions]] · [[#Detailed follow-up questions|Detailed follow-ups]]

## Basic interview questions

Start here. Answer each question in two or three sentences, then open the answer. For questions about your contribution, use a real example from your work. The follow-up links are optional.

### Project overview

- [ ] **01** What does your URL shortener do? ^basicu01

> [!answer]- Short answer
> It turns a long link into a short one that is easier to share. Users can choose a custom name, set an expiry time and check how many times the link was used.
>
> [[#^u01|Follow-up · U01]]

- [ ] **02** Can you give me an example of how it works? ^basicu02

> [!answer]- Short answer
> Suppose I shorten a long college registration link with the name fest26. The database stores fest26 and the original address together. When someone opens the short link, the browser gets sent to the registration page.
>
> [[#^u16|Follow-up · U16]]

- [ ] **03** Why build this when URL shorteners already exist? ^basicu03

> [!answer]- How to frame your answer
> Explain your actual motivation. A good technical reason to discuss is that a small user-facing feature involves several backend problems, including unique names, redirects, expiry and counting clicks correctly.
>
> [[#^u04|Follow-up · U04]]

- [ ] **04** Which feature did you personally implement? ^basicu04

> [!answer]- How to frame your answer
> Choose one change you made and trace it in the code. If you implemented expiry, explain how the browser sends the date, how the service checks it and what happens when somebody opens the link too late.
>
> [[#^u06|Follow-up · U06]]

### Java and short codes

- [ ] **05** How do you generate a short URL? ^basicu05

> [!answer]- Short answer
> The Java generator chooses six random characters from uppercase letters, lowercase letters and digits using SecureRandom. The service checks whether the code is taken, saves the mapping and attaches the code to the public base URL.
>
> [[#^u07|Follow-up · U07]]

- [ ] **06** What is a custom alias? ^basicu06

> [!answer]- Short answer
> It is a short name chosen by the user instead of a generated code. For example, fest26 is easier to remember. The service accepts 3 to 10 characters using letters, digits, underscores and hyphens.
>
> [[#^u21|Follow-up · U21]]

- [ ] **07** Can two different URLs get the same short code? ^basicu07

> [!answer]- Short answer
> The generator can pick the same code twice. The service checks for an existing mapping and tries another random code. A unique database constraint is the final safeguard when requests arrive at the same time.
>
> [[#^u23|Follow-up · U23]]

- [ ] **08** If I shorten the same URL twice, will I get the same link? ^basicu08

> [!answer]- Short answer
> Usually I get two different random codes. The service checks whether the short code is taken. It does not reuse an earlier code just because the destination matches. That allows separate expiry dates and click counts.
>
> [[#^u10|Follow-up · U10]]

- [ ] **09** Why do you need a database? Can you use a HashMap? ^basicu09

> [!answer]- Short answer
> A HashMap would work for a small in-memory demo. Its mappings disappear when the process restarts, and different servers would have different copies. PostgreSQL keeps the mappings available across restarts and can enforce unique codes.
>
> [[#^u05|Follow-up · U05]]

### Spring Boot and REST

- [ ] **10** Which APIs did you create? ^basicu10

> [!answer]- Short answer
> The main operations are POST /api/urls to create a link, GET /{code} to redirect and GET /{code}/stats to read statistics. The reviewed GitHub version also has GET /health for a basic service check.
>
> [[#^u02|Follow-up · U02]]

- [ ] **11** Why did you use POST for creating links and GET for opening them? ^basicu11

> [!answer]- Short answer
> Creation sends data and creates a saved mapping. Opening a link retrieves the redirect and works through an ordinary browser address. Recording a click is a side effect of serving that request.
>
> [[#^u18|Follow-up · U18]]

- [ ] **12** What happens when I click a short link? ^basicu12

> [!answer]- Short answer
> Spring extracts the code from the path. The service looks it up, checks expiry and updates the click count. The controller returns a redirect with the destination address. The browser then requests that address.
>
> [[#^u16|Follow-up · U16]]

- [ ] **13** What is a 302 response? Why did you use it? ^basicu13

> [!answer]- Short answer
> 302 tells the browser to go to the URL in the Location header temporarily. It fits a link that can expire. If every click must reach the backend, I would also set an explicit cache policy.
>
> [[#^u17|Follow-up · U17]]

- [ ] **14** What happens if the link is wrong or expired? ^basicu14

> [!answer]- Short answer
> A code that does not exist returns 404. A known code whose expiry time has passed returns 410. The service checks that before incrementing the click count.
>
> [[#^u19|Follow-up · U19]]

### Database and rate limiting

- [ ] **15** What fields are in your main table? ^basicu15

> [!answer]- Short answer
> The `url_mapping` table stores an internal ID, original URL, unique short code, creation time, optional expiry and click count. The user shares the short code while the database uses the ID as the primary key.
>
> [[#^u31|Follow-up · U31]]

- [ ] **16** How do you count clicks? Does that tell you how many people visited? ^basicu16

> [!answer]- Short answer
> Each successful redirect lookup increments the mapping’s counter. One person can click several times, and link previews may make requests too. The count measures redirect activity, not unique visitors.
>
> [[#^u26|Follow-up · U26]]

- [ ] **17** What is rate limiting, and why did you add it? ^basicu17

> [!answer]- Short answer
> Rate limiting caps how frequently a client can use an operation. The app limits link creation per IP address to reduce excessive requests. It uses Bucket4j and stores the buckets in memory.
>
> [[#^u34|Follow-up · U34]]

- [ ] **18** What will I see if I create too many links? ^basicu18

> [!answer]- Short answer
> Each IP bucket holds ten tokens and refills every two minutes. Each creation request uses one token. When none remain the API returns 429 and a retry delay. The page shows a countdown.
>
> [[#^u40|Follow-up · U40]]

### Testing and improvement

- [ ] **19** How did you test the redirect feature? ^basicu19

> [!answer]- Short answer
> The controller test uses MockMvc with a simulated service result and checks the redirect response. The service test checks that a valid lookup returns the original URL and changes the counter from five to six. A database concurrency test would cover simultaneous clicks.
>
> [[#^u53|Follow-up · U53]]

- [ ] **20** If your link went viral, what would you improve first? ^basicu20

> [!answer]- Short answer
> I would measure lookup time and counter-update time separately. If repeated lookups are slow, cache popular destinations with their expiry. If many updates to one row cause delays, I would consider grouping click updates and explain the delay in stats.
>
> [[#^u44|Follow-up · U44]]

[[#Basic interview questions|Repeat the basics]] · [[07 Projects/02 Projects|Choose another project]]

## Detailed follow-up questions


Keep three guarantees separate. One code has one destination, expired links stop redirecting, and the counter has a precise meaning under concurrency.

56 follow-ups · 16 marked ★ for deeper revision. Say your answer aloud, then open the fold. Tick only after you can explain the trade-off and a test. Changes suggested with *would*, *add* or *proposed* are design exercises.

- [[#Pitch and résumé claims| > Pitch and résumé claims]] · U01–U06
- [[#Java, hashing and probability| > Java, hashing and probability]] · U07–U13
- [[#Spring MVC and HTTP| > Spring MVC and HTTP]] · U14–U22
- [[#PostgreSQL, JPA and concurrency| > PostgreSQL, JPA and concurrency]] · U23–U33
- [[#Rate limiting and security| > Rate limiting and security]] · U34–U43
- [[#Scaling, caching and networking| > Scaling, caching and networking]] · U44–U50
- [[#Frontend, testing and deployment| > Frontend, testing and deployment]] · U51–U56

## Pitch and résumé claims

[[Scaling the shortener and booking service|Scaling the shortener and booking service]] covers the main concurrency issues. Start with the contract the user sees.

**Code** · [UrlShortenerController.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/controller/UrlShortenerController.java) · [HealthController.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/controller/HealthController.java) · [UrlMappingServiceImpl.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingServiceImpl.java) · [UrlMapping.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/entity/UrlMapping.java)

- [ ] **U01 ★** What did you build, and what is hard beyond generating six characters? ^u01

> [!answer]- Compare your answer
> A client submits a destination, an optional alias and an optional expiry. Spring validates them and stores a code-to-URL mapping in PostgreSQL. A subsequent GET checks the mapping, updates a counter and returns a redirect. The hard parts are unique allocation under contention, enforcing deadlines and keeping analytics from slowing a popular link.

- [ ] **U02 ★** Your résumé says 5+ APIs. Name the routes and their response shapes. ^u02

> [!answer]- Compare your answer
> POST `/api/urls` returns the original URL, short URL and code. GET `/{code}` returns 302 and Location. GET `/{code}/stats` returns the destination, code, creation time and clicks. The GitHub snapshot adds GET `/health` returning ok. That is three product operations and a health check. Verify any further routes against the version you presented.
>
> **Follow-up** · Custom aliases and expiry are options on create. Counting them again as separate HTTP endpoints would inflate the count.

- [ ] **U03** What does 100+ shortened URLs measure? ^u03

> [!answer]- Compare your answer
> A creation count differs from unique visitors, successful redirects and peak requests per second. Reconstruct the dated count from successful inserts or a creation event log, identify test traffic and deleted mappings, and state the observation period. Page views are weak evidence for successful writes.

- [ ] **U04** How would you defend the expression production-ready? ^u04

> [!answer]- Compare your answer
> Name what was actually deployed and tested. Then show measured availability, p95 redirect latency, error rates, backup restore evidence, safe migrations, abuse handling and a rollback plan if available. Without that evidence describe a deployed project with explicit remaining risks.

- [ ] **U05** Why PostgreSQL for what looks like a key-value lookup? ^u05

> [!answer]- Compare your answer
> Unique aliases, constraints and atomic updates fit a relational store. A key-value cache can accelerate repeated reads later. A managed key-value database would need conditional creates, expiration semantics and an analytics plan. At the demonstrated scale, one primary is easier to operate.

- [ ] **U06** What would you demonstrate first in two minutes? ^u06

> [!answer]- Compare your answer
> Create an alias, inspect its response, request the alias with redirect following disabled, then retrieve stats. Repeat the alias for a conflict and use a controlled clock for expiry. Annotate the distinction between a successful lookup and a completed visit. Choose a concrete decision you personally made.


## Java, hashing and probability

Use [[01 OOPs/18 Collections Internals|Collections Internals]] and [[Java from buckets to concurrent requests|Java from buckets to concurrent requests]] for Java vocabulary. Derive the numbers instead of memorizing them.

**Code** · [ShortCodeGenerator.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/util/ShortCodeGenerator.java) · [RateLimiterService.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/RateLimiterService.java) · [UrlMappingServiceImpl.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingServiceImpl.java) · [UrlMappingService.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingService.java)

- [ ] **U07 ★** Is the short code a hash, a Base62 integer or a random string? ^u07

> [!answer]- Compare your answer
> ShortCodeGenerator draws six independent indexes using SecureRandom into a shuffled alphabet of digits and upper- and lowercase letters. This uses 62 symbols but does not encode a row ID or hash the destination. The table supplies the reverse lookup. The same URL can receive multiple codes.

- [ ] **U08 ★** How large is the space? At one million allocations is a collision likely? ^u08

> [!answer]- Compare your answer
> Assuming uniform independent draws and case-sensitive storage, N = 62⁶ = 56,800,235,584. With one million distinct occupied codes the next draw hits one with probability about 0.00176%. Across one million raw draws, the expected number of colliding pairs is n(n−1)/(2N) ≈ 8.80. The chance of at least one collision is about 99.985% using the birthday approximation.
>
> **Follow-up** · A high chance of ever retrying and a low cost for the next allocation are compatible. A database constraint still decides uniqueness.

- [ ] **U09** What changes if the generator uses seven characters? ^u09

> [!answer]- Compare your answer
> Capacity multiplies by 62. For occupied fraction f, the expected tries under uniform draws is 1/(1−f). Today the loop has no attempt limit. Bound retries, monitor conflicts and change generated length before saturation. Preserve old codes and check the ten-character column limit.

- [ ] **U10** Compare an encoded sequence, a truncated hash and random codes. ^u10

> [!answer]- Compare your answer
> A unique sequence encoded bijectively avoids generated collisions in its own namespace but reveals order and needs allocation coordination. A truncated digest is deterministic but collides and complicates multiple expirations for one URL. Random allocation avoids a central sequence and needs conflict handling. Custom aliases can overlap all three schemes.

- [ ] **U11** Why use SecureRandom and StringBuilder? Does either guarantee uniqueness? ^u11

> [!answer]- Compare your answer
> SecureRandom makes draws less predictable. StringBuilder mutates a local character buffer, so construction costs O(L) for length L. The builder is per invocation. The shared generator supplies randomness. Neither prevents collisions. A short public code must never serve as authorization to private data.

- [ ] **U12** What is the difference between a HashMap collision and a short-code collision? ^u12

> [!answer]- Compare your answer
> A hash bucket can hold several unequal keys that equals distinguishes. A short-code collision means the public identifier itself is equal, so two destinations would be ambiguous. A hash table cannot resolve the product decision. Reject or reallocate before returning a mapping.

- [ ] **U13** How would you make random collisions easy to test? ^u13

> [!answer]- Compare your answer
> Extract an injected CodeGenerator interface. Provide a fake yielding occupied, occupied, free. Verify three draws, one successful mapping and the correct response. A second fake always returns an occupied code to test exhaustion after adding a retry limit. Inject Clock for the same reason.


## Spring MVC and HTTP

Review [[05 SpringBoot/01 My Learning SpringBoot/01 Phase 1 Introduction And Spring MVC/08 Exception Handling|Spring MVC exception handling]] and the HTTP sections in your CN notes. These questions ask what a client actually observes.

**Code** · [UrlShortenerController.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/controller/UrlShortenerController.java) · [CreateShortUrlRequest.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/DTO/request/CreateShortUrlRequest.java) · [ShortUrlResponse.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/DTO/response/ShortUrlResponse.java) · [UrlStatsResponse.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/DTO/response/UrlStatsResponse.java) · [GlobalExceptionHandler.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/exceptions/GlobalExceptionHandler.java) · [UrlMappingServiceImpl.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingServiceImpl.java) · [HealthController.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/controller/HealthController.java)

- [ ] **U14 ★** Trace a create request through MVC. ^u14

> [!answer]- Compare your answer
> The request maps to UrlShortenerController. The matching interceptor can reject it before controller invocation. MVC binds JSON and validates the DTO. UrlMappingServiceImpl parses the destination, selects a custom or generated code, checks time, saves the entity and builds the short URL using app.base-url. The controller returns a DTO with 200 today.

- [ ] **U15** Would you return 200, 201 or 202? Is create idempotent? ^u15

> [!answer]- Compare your answer
> The existing synchronous endpoint returns 200. A resource-creation contract could use 201 with Location. Use 202 only for accepted work still pending. Repeating an ordinary POST can create two random codes. Add a scoped idempotency key and compare payload fingerprints for safe retries.

- [ ] **U16 ★** What exactly happens after the browser sees 302? ^u16

> [!answer]- Compare your answer
> Spring sends a Location header with the destination and no destination page body. The browser makes a second request to that host. The shortener does not relay the page. The destination may be down even though the shortener already recorded a click. Inspect the first response separately when debugging.

- [ ] **U17** Why 302 over 301, 307 or 308? ^u17

> [!answer]- Compare your answer
> A temporary redirect fits links whose validity may change. 301 and 308 signal permanence. 307 and 308 explicitly preserve the request method. This route uses GET, so method conversion is not the main issue. Set explicit cache policy when every visit or expiry check must reach the service.

- [ ] **U18** Can a GET increment a counter and remain safe and idempotent? ^u18

> [!answer]- Compare your answer
> The requested effect is retrieving a redirect. Incidental logging can occur on each request under HTTP semantics. The observable analytics count is still sensitive to retries, bots, previews and prefetch. Never promise unique human visits from this raw count.

- [ ] **U19** Which failures map to 400, 404, 409, 410, 429 and 500? ^u19

> [!answer]- Compare your answer
> Invalid input maps to 400, missing code to 404, a known duplicate alias to 409 and an expired redirect to 410. The interceptor writes 429 directly. Unclassified failures reach the generic 500 handler. A database uniqueness violation needs explicit translation to preserve the expected 409 under races.

- [ ] **U20 ★** Why might a successfully created alias never redirect? ^u20

> [!answer]- Compare your answer
> The current GitHub version has a literal GET `/health` mapping. The alias health matches the validation rule but a literal route is more specific than `/{code}`. Reserve infrastructure and static names or move public links to `/r/{code}`. Test creation and actual resolution across proxy and controller boundaries.

- [ ] **U21** Where does validation happen, and what can it miss? ^u21

> [!answer]- Compare your answer
> Valid activates NotBlank on originalUrl. Service code uses URI.create followed by toURL and validates a trimmed nonempty custom alias against 3–10 letters, digits, underscore or hyphen. Whitespace-only custom input selects generation. Require an explicit HTTP or HTTPS scheme, valid host, length budget and a policy for self-links.

- [ ] **U22** How do 404 and 410 interact with reusing an expired alias? ^u22

> [!answer]- Compare your answer
> A known expired row gives 410 on redirect. Stats still looks up the row without an expiry check and existence checks still reserve it. Reassignment could send an old printed link to a new destination. Keep a tombstone or document a deliberate reuse policy and account for cached responses.


## PostgreSQL, JPA and concurrency

[[Scaling the shortener and booking service|Scaling the shortener and booking service]] gives an atomic increment. Here the interview adds expiry, retries and returned rows.

**Code** · [UrlMapping.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/entity/UrlMapping.java) · [UrlMappingrepo.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/repository/UrlMappingrepo.java) · [UrlMappingServiceImpl.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingServiceImpl.java) · [GlobalExceptionHandler.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/exceptions/GlobalExceptionHandler.java)

- [ ] **U23 ★** Two callers both see an available alias. What happens next? ^u23

> [!answer]- Compare your answer
> T1 reads false, T2 reads false, then both attempt an insert. A real unique constraint on short_code permits at most one committed mapping. The entity requests uniqueness. Verify the deployed index. A failed pre-check is already handled, while a late database conflict can reach generic error handling.

- [ ] **U24** How should generated and user-selected conflicts differ? ^u24

> [!answer]- Compare your answer
> For a requested alias return 409 and allow the user to choose. For a generated collision draw another candidate within a bounded retry budget. Use an insert that reports whether it won, such as PostgreSQL ON CONFLICT DO NOTHING RETURNING. Avoid retrying arbitrary database failures as alias collisions.

- [ ] **U25** Why doesn't `@Transactional` fix the pre-check race by itself? ^u25

> [!answer]- Compare your answer
> With ordinary read-committed behavior two transactions can both observe absence. A unique constraint enforces the invariant even across instances. A serialization failure at a stricter level requires retrying the transaction. A Java synchronized block would coordinate only calls sharing that monitor.

- [ ] **U26 ★** Give a lost-update trace using concrete values. ^u26

> [!answer]- Compare your answer
> Two redirects load 41. Each calculates 42 and saves 42, leaving 42 instead of 43. A thread-safe map for IP buckets is unrelated to this database write. Use a database expression that increments the existing row atomically. Prove it with simultaneous requests and a final database read.

- [ ] **U27 ★** How can one database statement check expiry, increment and return the destination? ^u27

> [!answer]- Compare your answer
> Update by short_code with an additional predicate requiring no expiry or expiry later than the chosen cutoff. Set click_count = click_count + 1 and RETURNING original_url. If no row is returned, distinguish absent from expired if the contract requires it. A separate lookup can race with cleanup. See the worked SQL exercise.

- [ ] **U28** Compare optimistic locking, pessimistic locking and an atomic increment. ^u28

> [!answer]- Compare your answer
> A version field detects stale saves and requires retries. A row lock serializes a multi-step decision but holds a lock longer. A single conditional update keeps this counter simple. A viral alias still concentrates writes on one row, so consider asynchronous counting if exact immediate stats are unnecessary.

- [ ] **U29** What is wrong with only checking `isBefore(now)`? ^u29

> [!answer]- Compare your answer
> At exact equality the current checks treat the deadline as still valid. Define the intended half-open interval explicitly. Reject expiry at or before now for creation and accept a redirect only if now is before expiry. Inject a fixed clock and test just before, exactly at and just after the boundary.

- [ ] **U30** How do time zones affect expiry and stats? ^u30

> [!answer]- Compare your answer
> The browser converts a locally entered time to an ISO instant. The request and entity use OffsetDateTime for expiry. CreatedAt is LocalDateTime without an offset. Document conversion to UTC, preserve a clear wire format and test equal instants with different offsets and daylight-saving transitions.

- [ ] **U31** What purpose do the entity annotations serve? ^u31

> [!answer]- Compare your answer
> An identity ID gives an internal key. The public code is unique, non-null and length 10. TEXT holds the destination. CreationTimestamp sets creation time and Builder.Default preserves the initial zero counter when the builder omits it. Verify a migration also protects inserts outside Hibernate.

- [ ] **U32** Which indexes would you add, and which would you avoid? ^u32

> [!answer]- Compare your answer
> Use the unique B-tree on short_code for point lookups and avoid a duplicate index. A cleanup job may justify an expiry index over rows with deadlines. Indexing click_count adds write maintenance on every redirect. Inspect plans, row counts and write latency before adding a leaderboard index.

- [ ] **U33** Will saving a mapping always issue exactly one INSERT? ^u33

> [!answer]- Compare your answer
> A new entity with a generated ID normally follows persist. A detached existing entity can require merge. Flush timing and identity generation affect SQL timing. The service has no broad transaction around the entire redirect. Inspect SQL and transaction boundaries before claiming a query count or atomic read-modify-write.


## Rate limiting and security

Connect the rate limiter design notes to the actual path patterns, headers and refill schedule.

**Code** · [CorsConfig.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/config/CorsConfig.java) · [RateLimitInterceptor.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/config/RateLimitInterceptor.java) · [WebMvcConfig.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/config/WebMvcConfig.java) · [RateLimiterService.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/RateLimiterService.java) · [script.js](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/Frontend/script.js)

- [ ] **U34 ★** Where is the rate limit enforced and which endpoints escape that policy? ^u34

> [!answer]- Compare your answer
> WebMvcConfig attaches a HandlerInterceptor to `/api/urls/**`. Its preHandle resolves a bucket, attempts to consume one token and returns false after writing a rejection. The general redirect and stats mappings lie outside this rule. Apply separate policies for creation, reads and abusive bursts.

- [ ] **U35 ★** How many requests can arrive in two seconds around a refill? ^u35

> [!answer]- Compare your answer
> A bucket starts with capacity ten and gains ten at each two-minute interval up to capacity. If ten tokens remain just before a refill, ten requests can consume them and ten more can succeed just after. This is not a strict rolling-window cap. Test with a fixed time source.

- [ ] **U36** What makes `computeIfAbsent` useful here? ^u36

> [!answer]- Compare your answer
> ConcurrentHashMap atomically installs a bucket for an absent IP key, preventing two newly created quotas for the same key in one map. The bucket itself must support concurrent consumption. Keep the mapping function short. This guarantee ends at the JVM boundary.

- [ ] **U37** Why might the limiter use more memory every week? ^u37

> [!answer]- Compare your answer
> The map retains keys for previously seen addresses and has no eviction here. Estimate distinct keys times retained bytes using a heap profile. Use bounded idle expiration that preserves active quota semantics. Monitor key count, evictions and throttling. Premature eviction resets a client's budget.

- [ ] **U38** How do proxies and shared networks change the meaning of client IP? ^u38

> [!answer]- Compare your answer
> The interceptor takes the first forwarded entry when present and otherwise uses the remote address. Establish a trusted proxy boundary that normalizes forwarding headers. Shared campus networks can make unrelated users consume one budget. Prefer authenticated identity where available and layer broad IP limits for anonymous traffic.

- [ ] **U39 ★** What happens when Render runs three replicas? ^u39

> [!answer]- Compare your answer
> Three independent full buckets can admit up to thirty immediate requests for one client across all replicas. Restarts reset local state. Use a gateway or atomic shared store operation that refills, consumes and expires state together. Decide whether creation should be denied or locally limited if the store is unavailable.

- [ ] **U40** How does the UI know when to retry? ^u40

> [!answer]- Compare your answer
> The response exposes X-Rate-Limit-Remaining on success. On exhaustion the interceptor writes 429 and X-Rate-Limit-Retry-After-Seconds. Integer division rounds down and the UI falls back to 120 for a falsy parsed zero. Round upward, supply standard Retry-After too, and test a subsecond remainder.

- [ ] **U41** Why can browser JavaScript fail to read a header visible in developer tools? ^u41

> [!answer]- Compare your answer
> Cross-origin JavaScript can access only permitted response headers. CorsConfig exposes both custom limit headers. A same-origin Netlify rewrite changes the browser boundary. Inspect the browser-visible URL and distinguish allowed request headers from exposed response headers.

- [ ] **U42** Do public redirects need JWT? What about the stats endpoint? ^u42

> [!answer]- Compare your answer
> Public sharing requires anonymous redirects. The current stats response includes destination and count with no owner check in the controller. If analytics are private, add ownership and protect stats and management operations while preserving public resolution. A guess-resistant code is not proof of identity.

- [ ] **U43** How would you handle malicious destinations without becoming a crawler? ^u43

> [!answer]- Compare your answer
> Validate schemes and hosts, provide reporting and takedown, apply abuse quotas and evaluate destination reputation. The current redirect returns Location. A future preview fetch would introduce server-side network access, so isolate that component and restrict its network access independently.


## Scaling, caching and networking

Use [[06 System Design/01 System Design/02 System Design Basics/07. Caching|7. Caching]], [[06 System Design/01 System Design/02 System Design Basics/06. Database Replication|6. Database Replication]] and [[06 System Design/01 System Design/02 System Design Basics/05. Load Balancer|5. Load Balancer]] for the underlying trade-offs.

**Code** · [UrlMappingServiceImpl.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/UrlMappingServiceImpl.java) · [UrlShortenerController.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/controller/UrlShortenerController.java) · [RateLimiterService.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/main/java/com/Project/URL/Shortner/service/RateLimiterService.java)

- [ ] **U44 ★** Design the read path for a viral alias. ^u44

> [!answer]- Compare your answer
> Cache destination and absolute expiry together. On a hit recheck time. On a miss query the primary or an appropriate replica and populate with bounded TTL. Coalesce misses for hot keys. If every click still synchronously updates one row, that write remains the bottleneck.

- [ ] **U45** How would you keep analytics when serving redirects from cache? ^u45

> [!answer]- Compare your answer
> Define a counted event at the redirect decision. Emit an event with a stable ID and aggregate by code and time bucket. Deduplicate repeated deliveries before updating totals. Accept a stated delay. A crash between responding and publishing can lose events unless a durable handoff occurs first.

- [ ] **U46** When would you permit a stale read? ^u46

> [!answer]- Compare your answer
> An analytics dashboard can tolerate a documented delay. A newly created code read from a lagging replica may look absent and get negatively cached. Retry appropriate misses on the primary or use read-after-write routing. A removed or expired destination needs stricter invalidation.

- [ ] **U47** How would you shard this table? What remains difficult? ^u47

> [!answer]- Compare your answer
> Route by a stable hash of the public code so creation and lookup reach the same authority. Use virtual partitions to ease movement and route custom aliases identically. One viral code still maps to one partition. Spread its reads with caches and scale its analytics separately.

- [ ] **U48** Estimate load for ten million daily redirects and one hundred thousand creates. ^u48

> [!answer]- Compare your answer
> Illustrative averages are about 116 redirects and 1.16 creates per second. At a tenfold peak plan for roughly 1,160 redirects per second. At 500 bytes per new mapping that is 50 MB per day before indexes, replicas and backups. Measure skew, latency and retention before choosing infrastructure.

- [ ] **U49** Trace a slow click through the network. ^u49

> [!answer]- Compare your answer
> Separate DNS, TCP and TLS setup, proxy routing, application wait, database lookup and update, and time to the first 302. Then measure the destination separately. A slow destination is outside the shortener response time. Compare warm and cold starts and correlate trace IDs.

- [ ] **U50** What would you do if the database were unavailable? ^u50

> [!answer]- Compare your answer
> Reject new writes clearly. For public links consider a bounded cached response only while its expiry and takedown policy permit it. Decide whether analytics may be delayed or dropped. Recover with bounded retries and monitor backlog. Avoid labeling a storage outage as a permanent 404.


## Frontend, testing and deployment

The résumé gives a test count. Use the methods and assertions to show what the suite can establish.

**Code** · [script.js](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/Frontend/script.js) · [_redirects](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/Frontend/_redirects) · [UrlShortenerControllerTest.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/test/java/com/Project/URL/Shortner/controller/UrlShortenerControllerTest.java) · [UrlMappingServiceImplTest.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/test/java/com/Project/URL/Shortner/service/UrlMappingServiceImplTest.java) · [UrlShortnerApplicationTests.java](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/src/test/java/com/Project/URL/Shortner/UrlShortnerApplicationTests.java) · [Dockerfile](https://github.com/Mritunjay28/URL_Shortner/blob/7bffcf91d8403487bb471462b7bf1ebc151a8239/Dockerfile)

- [ ] **U51 ★** How many tests can you point to? What does each kind isolate? ^u51

> [!answer]- Compare your answer
> I count seven service tests using Mockito and six controller tests using WebMvcTest and MockMvc, plus a separate context-load test. The service tests stub the repository. The MVC tests substitute the service. Neither proves PostgreSQL locking or live deployment behavior. These are source counts, with execution status unverified.

- [ ] **U52** What is the difference between Mock, InjectMocks and MockitoBean? ^u52

> [!answer]- Compare your answer
> Mock creates a test double. InjectMocks constructs the service under test with those doubles. MockitoBean substitutes a dependency in the Spring test context. MockMvc exercises the MVC pipeline without a live port. Verify the interceptor and its dependencies are included when testing limits.

- [ ] **U53** What does the existing increment test prove, and what would you add? ^u53

> [!answer]- Compare your answer
> The test already starts at 5, checks the in-memory value is 6, verifies save and checks the destination. Add a no-save assertion for the expired path. Then use separate database transactions and read the committed value after two concurrent redirects. A mock cannot establish that both increments survived.

- [ ] **U54 ★** How would you reproduce the duplicate alias race reliably? ^u54

> [!answer]- Compare your answer
> Use two workers, separate transactions and a barrier after both observe absence. Attempt the same alias with different destinations. Require one winner, one documented conflict, one committed row and the winning URL on readback. Run against isolated PostgreSQL and avoid a shared test transaction or timing sleeps.

- [ ] **U55** Why is API_BASE empty on a separately hosted frontend? ^u55

> [!answer]- Compare your answer
> The script calls relative paths. Netlify's _redirects rewrites API and catch-all paths to the Render service with a proxy rule. That internal rewrite differs from the 302 returned to a visitor. Verify static assets, stats, route precedence and the externally configured app.base-url.

- [ ] **U56** How do you validate a release safely? ^u56

> [!answer]- Compare your answer
> The Dockerfile packages with tests skipped. Run tests separately in CI, apply compatible migrations, smoke-test creation, Location, stats, expiry and 429 in staging, and observe errors before increasing traffic. The GitHub health controller returning ok only shows basic responsiveness. Test database readiness separately.

## Technical references

[HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html) · [PostgreSQL conflict handling](https://www.postgresql.org/docs/16/sql-insert.html)

[[07 Projects/03 Project coverage and sources|PDF and code comparison]] · [[07 Projects/02 Projects|Choose another project]]
