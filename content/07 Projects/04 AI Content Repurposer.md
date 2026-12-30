---
share: true
---

# AI Content Repurposer

[[07 Projects/02 Projects|All projects]] · [[07 Projects/07 Practical interview exercises|Whiteboard exercises]] · [GitHub snapshot](https://github.com/Mritunjay28/AI_Content_Repurposer/tree/feb6631b3f455c0e7f2ca47987125383ba648285)

**Video URL → transcript → three drafts → owner’s history**

[[#Basic interview questions|20 basic questions]] · [[#Detailed follow-up questions|Detailed follow-ups]]

## Basic interview questions

Start here. Answer each question in two or three sentences, then open the answer. For questions about your contribution, use a real example from your work. The follow-up links are optional.

### Project overview

- [ ] **01** Can you explain your project in simple terms? ^basica01

> [!answer]- Short answer
> A creator pastes a YouTube link and gets three drafts from the video’s captions. They get a thread for X, a LinkedIn post and a blog summary. They can sign in later and reopen saved drafts.
>
> [[#^a01|Follow-up · A01]]

- [ ] **02** Why would someone use this instead of asking Gemini directly? ^basica02

> [!answer]- Short answer
> The app fetches the transcript, asks for all three formats in one request and keeps the results in the user’s history. That saves the creator from copying captions and organizing separate responses.
>
> [[#^a14|Follow-up · A14]]

- [ ] **03** What part of this project did you build yourself? ^basica03

> [!answer]- How to frame your answer
> Choose one part you actually wrote. Explain its input, one decision you made and the result you checked. If you worked on history, for example, walk through how the service finds the signed-in user. Credit the APIs for transcription data and text generation.
>
> [[#^a06|Follow-up · A06]]

- [ ] **04** What happens when I click Generate? ^basica04

> [!answer]- Short answer
> The browser sends the link and my login token to Spring Boot. After checking my identity, the backend gets the transcript, sends it to Gemini, saves the drafts under my account and returns them to the page.
>
> [[#^a14|Follow-up · A14]]

### Java and Spring Boot

- [ ] **05** Why did you use Spring Boot for this project? ^basica05

> [!answer]- Short answer
> It brings together three things this app needs. Spring MVC handles requests, Spring Security checks identity and Spring Data JPA saves users and drafts. That leaves the service code free to coordinate the two external APIs.
>
> [[#^a02|Follow-up · A02]]

- [ ] **06** What does your controller do? Why do you need a service? ^basica06

> [!answer]- Short answer
> ContentController receives the request and passes the URL to ContentGenerationService. The service coordinates captions, generation and saving. This lets me test the workflow separately from HTTP handling.
>
> [[#^a15|Follow-up · A15]]

- [ ] **07** Where did you use Java Streams? ^basica07

> [!answer]- Short answer
> The transcript arrives as a list of short segments. The code uses `map` to take the text from each segment and `joining` to put those strings together with spaces, in the same order.
>
> [[#^a07|Follow-up · A07]]

- [ ] **08** What is a DTO? Can you give me one example from your code? ^basica08

> [!answer]- Short answer
> A DTO carries the fields needed for a particular request or response. ContentHistoryResponse gives the sidebar an ID, URL and creation time. The browser only needs the full text when the user opens an item.
>
> [[#^a44|Follow-up · A44]]

### Login and Spring Security

- [ ] **09** What is the difference between signing up and signing in? ^basica09

> [!answer]- Short answer
> Signup creates a user after checking the username and email and hashing the password. Signin checks the credentials of an existing user. On success the backend returns a signed token.
>
> [[#^a21|Follow-up · A21]]

- [ ] **10** How do you store passwords? Can you get the original password back? ^basica10

> [!answer]- Short answer
> The app stores a BCrypt hash. At login the password encoder checks the submitted password against the stored value. There is no decryption step. A random salt lets two users with the same password have different stored hashes.
>
> [[#^a22|Follow-up · A22]]

- [ ] **11** What is a JWT, and why did you use it? ^basica11

> [!answer]- Short answer
> A JSON Web Token is a way to carry claims. This app signs a token containing the username and time information. The browser sends it on later requests so the backend can identify the user without keeping an HTTP login session.
>
> [[#^a32|Follow-up · A32]]

- [ ] **12** What are the three parts of your JWT? ^basica12

> [!answer]- Short answer
> The header describes the signing method. The payload contains the username, issue time and expiry. The signature lets the server check that the signed data is intact. Anyone holding the token can read its payload.
>
> [[#^a30|Follow-up · A30]]

- [ ] **13** When I open my history, what checks my token first? ^basica13

> [!answer]- Short answer
> A Spring Security filter reads the bearer token before the controller runs. It verifies the token, loads the user and puts the authenticated identity into the security context. The service uses that identity to fetch my history.
>
> [[#^a23|Follow-up · A23]]

- [ ] **14** What is the difference between authentication and authorization in your app? ^basica14

> [!answer]- Short answer
> Authentication answers “Who are you?” A valid login establishes that I am Alice. Authorization answers “Can you do this?” When I open a saved draft the service checks whether Alice owns it.
>
> [[#^a29|Follow-up · A29]]

- [ ] **15** What happens when my token expires? ^basica15

> [!answer]- Short answer
> The configured lifetime is 15 minutes. An expired token cannot establish identity for a protected request, so the API can return 401. The Generate screen clears the token and redirects to login. The current app has no automatic refresh flow.
>
> [[#^a31|Follow-up · A31]]

### Database and external APIs

- [ ] **16** How are users and generated posts connected in the database? ^basica16

> [!answer]- Short answer
> One user can have many history entries. Each entry has a `user_id` pointing back to its owner. That lets the app list one user’s drafts and check ownership when opening or deleting one.
>
> [[#^a41|Follow-up · A41]]

- [ ] **17** Which two external APIs did you use? What does each one do? ^basica17

> [!answer]- Short answer
> The transcript API through RapidAPI supplies the caption segments. Gemini takes the combined text and drafts the three formats. Gemini receives the transcript in this flow, so it does not need to watch the video.
>
> [[#^a50|Follow-up · A50]]

- [ ] **18** What happens if a video has no captions? ^basica18

> [!answer]- Short answer
> The current code expects caption segments. An empty list can turn into an empty string, and missing data can cause an error. I would stop before calling Gemini and tell the user that captions are unavailable.
>
> [[#^a51|Follow-up · A51]]

### Testing and improvement

- [ ] **19** How would you test whether my saved content is private? ^basica19

> [!answer]- Short answer
> Create two test users and save a draft for each. Sign in as one user and check that the other person’s draft is absent from the list. Try opening and deleting the other draft by ID, then verify the original owner can still read it.
>
> [[#^a61|Follow-up · A61]]

- [ ] **20** What was a difficult part of this project, and how did you handle it? ^basica20

> [!answer]- How to frame your answer
> Pick an issue you actually worked on. One example in the code is reading Gemini output as JSON. The service strips Markdown fences before parsing. Explain what you personally observed, how you checked the fix and what happens if a required field is still missing.
>
> [[#^a53|Follow-up · A53]]

[[#Basic interview questions|Repeat the basics]] · [[07 Projects/02 Projects|Choose another project]]

## Detailed follow-up questions


Start with the request path. Then explain which facts come from the token, which come from the database and what happens if generation only partly succeeds.

63 follow-ups · 23 marked ★ for deeper revision. Say your answer aloud, then open the fold. Tick only after you can explain the trade-off and a test. Changes suggested with *would*, *add* or *proposed* are design exercises.

- [[#Pitch and résumé claims| > Pitch and résumé claims]] · A01–A06
- [[#Java and OOP| > Java and OOP]] · A07–A13
- [[#Spring Boot and REST| > Spring Boot and REST]] · A14–A20
- [[#Spring Security and passwords| > Spring Security and passwords]] · A21–A29
- [[#JWT lifecycle and browser security| > JWT lifecycle and browser security]] · A30–A40
- [[#JPA, SQL and transactions| > JPA, SQL and transactions]] · A41–A48
- [[#RapidAPI, Gemini and reliability| > RapidAPI, Gemini and reliability]] · A49–A58
- [[#Frontend, tests and deployment| > Frontend, tests and deployment]] · A59–A63

## Pitch and résumé claims

ai.pdf pp. 1–2 and 8–9 cover the pitch and database choice. Reconcile them with the current build.

**Code** · [pom.xml](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/pom.xml) · [AuthenticateController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/AuthenticateController.java) · [ContentController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/ContentController.java) · [HealthController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/HealthController.java) · [WebSecurityConfig.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/WebSecurityConfig.java) · [application.properties](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/resources/application.properties)

- [ ] **A01 ★** Explain your project in 45 seconds. Why does a creator need it? ^a01

> [!answer]- Compare your answer
> A creator has one video and three different writing tasks. The browser sends a YouTube link to a Spring API. RapidAPI supplies captions, Gemini drafts a thread, a LinkedIn post and a blog summary, and the API saves the drafts against the signed-in user. The useful result is three editable drafts and a way to reopen them. The main dependency is caption availability.
>
> **Follow-up** · Can it handle a silent video? There is no audio transcription stage in this path. Report missing captions and offer a transcript input as an extension.

- [ ] **A02** Why Spring Boot and Java 21 for two HTTP calls? ^a02

> [!answer]- Compare your answer
> The workflow also needs identity, ownership checks, validation, persistence and error handling. Spring integrates those with a typed Java model. The cost is framework configuration and a JVM footprint. Compare a smaller Python API on team skills, deployment cost and maintenance. Provider latency would still dominate a slow generation.

- [ ] **A03 ★** The résumé says MySQL. What database would a fresh build expect? ^a03

> [!answer]- Compare your answer
> The current POM includes the PostgreSQL driver. The datasource URL comes from DB_URL and the history fields use TEXT. MySQL is the résumé description. Verify the deployment's JDBC scheme and migration history before identifying the live database or claiming a migration. Keep credentials off screen.

- [ ] **A04 ★** Can you list the nine protected endpoints and show an admin restriction? ^a04

> [!answer]- Compare your answer
> I count nine application mappings. Two public POSTs under `/api/v1/auth` are signup and signin. Under `/api/v1/content` there are GET test, POST transcript, POST generate, GET history, GET history/{id} and DELETE history/{id}. GET `/api/v1/health/test` is also behind the catch-all. That gives seven authenticated mappings in this configuration. Documentation paths are separate.
>
> **Follow-up** · The service checks history ownership. I found role authorities but no role-gated application mapping here. Demonstrate an actual role rule before claiming enforced RBAC.

- [ ] **A05** How would you substantiate the 40+ minutes to under 3 minutes claim? ^a05

> [!answer]- Compare your answer
> Use the same videos, formats and quality bar for manual and assisted work. Record video lengths, number of trials, provider time, editing, failures and total time to publishable drafts. Show the median and range with sample size. If only a demo is available, describe a single observed example and avoid a universal speedup.

- [ ] **A06** What did you personally design, and where did AI help? ^a06

> [!answer]- Compare your answer
> Pick a real change you can open. Explain the first implementation, a failed input, your correction and the check you ran. Separate backend decisions, UI assistance and provider capabilities. The README mentions frontend assistance. Only describe debugging incidents you remember or can support with a commit.


## Java and OOP

Use [[01 OOPs/20 Streams|Streams]], [[01 OOPs/18 Collections Internals|Collections Internals]] and [[Java from buckets to concurrent requests|Java from buckets to concurrent requests]] for foundations. These prompts use the actual service methods.

**Code** · [ContentGenerationService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/ContentGenerationService.java) · [CustomUserDetailService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/CustomUserDetailService.java) · [GeminiService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/GeminiService.java) · [TranscriptService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/TranscriptService.java) · [YoutubeUtil.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/utility/YoutubeUtil.java)

- [ ] **A07 ★** Walk through the transcript stream. What happens on missing data? ^a07

> [!answer]- Compare your answer
> The ordered segment list becomes a stream. `map(TranscriptSegment::getText)` extracts strings and `Collectors.joining(" ")` concatenates them in encounter order. Work grows with segments plus output characters. An empty list yields an empty string, a null list or null segment can fail, and blank values can produce unusable input. Validate before calling Gemini.

- [ ] **A08** Why precompile a Pattern but create a new Matcher? ^a08

> [!answer]- Compare your answer
> YoutubeUtil recompiles the same expression for every call. A static final Pattern can be shared. Matcher stores progress for one input, so keep it local. Test simultaneous parses with different IDs. A faster regex still cannot establish that the host is YouTube.

- [ ] **A09** What does `final` protect in a singleton Spring service? ^a09

> [!answer]- Compare your answer
> It prevents reassignment of the field. The referenced builder or list can still change. Keep transcript, user and candidate state in method variables. Configure separate provider clients once and avoid mutating a shared builder during requests. Two parallel users should never share a draft.

- [ ] **A10** Why use `equals` on a username and `orElseThrow` on the lookup? ^a10

> [!answer]- Compare your answer
> String equality compares content. Reference identity can fail for separately loaded equal strings. Optional represents an absent row, and a typed exception at the boundary can distinguish an absent owner from infrastructure failure. A stable numeric subject also avoids identity changes on rename.

- [ ] **A11** How would you support another LLM without scattering conditionals? ^a11

> [!answer]- Compare your answer
> Introduce a `DraftGenerator` interface whose input is a transcript and whose output is a validated draft. Keep authentication and history in the orchestration service. Put Gemini response traversal inside its adapter. Inject a fake for tests. Add provider selection only when a second implementation is real.

- [ ] **A12** Why do Java 21 `getFirst()` and `Stream.toList()` matter here? ^a12

> [!answer]- Compare your answer
> An empty candidate or parts list makes getFirst fail before JSON parsing. Check both and handle blocked responses. History mapping uses toList, which produces an unmodifiable list. Sort in the query or build a mutable copy before in-place sorting.

- [ ] **A13** How does a checked JSON parsing error become an HTTP error? ^a13

> [!answer]- Compare your answer
> GeminiService catches parsing exceptions and wraps the cause in a RuntimeException. The advice returns 500. Keep the cause in protected logs, classify invalid provider output separately, and expose a safe error code. A failure during candidate traversal occurs before that catch.


## Spring Boot and REST

ai.pdf pp. 3–4 discuss injection and failure handling. Compare [[05 SpringBoot/01 My Learning SpringBoot/01 Phase 1 Introduction And Spring MVC/08 Exception Handling|Spring MVC exception handling]] and [[05 SpringBoot/01 My Learning SpringBoot/02 Phase 2 Spring JPA/02 JPA Mapping|JPA Mapping]].

**Code** · [AiContentRepurposerApplication.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/AiContentRepurposerApplication.java) · [WebClientConfig.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/config/WebClientConfig.java) · [AuthenticateController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/AuthenticateController.java) · [ContentController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/ContentController.java) · [GenerateContentRequest.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/dto/GenerateContentRequest.java) · [RegisterRequest.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/dto/RegisterRequest.java) · [GlobalExceptionHandler.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/exception/GlobalExceptionHandler.java) · [ContentGenerationService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/ContentGenerationService.java)

- [ ] **A14 ★** From a click to a saved row, identify each boundary. ^a14

> [!answer]- Compare your answer
> dashboard.js sends a bearer-authenticated POST to `/api/v1/content/generate`. After security, MVC binds the body to GenerateContentRequest. ContentGenerationService gets captions, calls Gemini, reads the authenticated name, loads User, fills ContentHistory and saves it. The DTO is returned and the browser refreshes history. The transcript-only route skips generation and persistence.

- [ ] **A15** How do the controller and service become beans? ^a15

> [!answer]- Compare your answer
> The application class starts Boot and scans its package tree. A RestController exposes request mappings and serializes response bodies. Service marks the workflow bean. Spring Data constructs repository proxies. Configuration supplies objects like the WebClient builder via Bean methods. A class outside scanning needs explicit registration.

- [ ] **A16** Why does Lombok injection work without field annotations? ^a16

> [!answer]- Compare your answer
> RequiredArgsConstructor supplies a constructor for required fields such as the final repositories. Spring can use a sole constructor. An explicit constructor like the one in ContentController works too. A unit test can supply fakes directly. Two provider beans implementing the same interface need a qualifier or a default.

- [ ] **A17 ★** Does `@NotBlank` stop an empty generation request today? ^a17

> [!answer]- Compare your answer
> The DTO declares the constraint, but generate and transcript take a RequestBody without Valid. Signup and signin explicitly use Valid. Add validation to both content routes, map validation failures to 400, and verify a blank request makes zero provider calls. A missing body and a present blank field fail at different stages.

- [ ] **A18** Why could a bad password or malformed body become a 500? ^a18

> [!answer]- Compare your answer
> The application advice has broad RuntimeException and Exception handlers. MVC exceptions can reach these handlers, while filter errors have separate security handling. Add specific mappings and test bad credentials, invalid JSON, field validation and missing tokens separately. Do not return raw exception messages.

- [ ] **A19** How would you evolve the API contract? ^a19

> [!answer]- Compare your answer
> Keep compatible additions optional. For a breaking change from synchronous drafts to asynchronous jobs, add a distinct job endpoint or version. Return 202 plus a status URL, then expose pending, completed and failed states. Scope every status and result read to the owner.

- [ ] **A20** How do you prevent two signups from creating the same username? ^a20

> [!answer]- Compare your answer
> The controller first checks username and email. Both checks can pass concurrently. The entity declares unique columns. Verify the deployed constraints and translate the specific conflicting insert to a stable conflict response. Also decide normalization and case rules before enforcing uniqueness.


## Spring Security and passwords

Build on [[05 SpringBoot/01 My Learning SpringBoot/03 Phase 3 Security & Authentication/01 Basic/01 Spring Security Basics|Spring Security Basics]] and [[Repurposer authentication and ownership|Repurposer authentication and ownership]]. Distinguish credential login from later bearer requests.

**Code** · [AuthenticateController.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/controller/AuthenticateController.java) · [AuthEntryPointJwt.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/AuthEntryPointJwt.java) · [WebSecurityConfig.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/WebSecurityConfig.java) · [CustomUserDetailService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/CustomUserDetailService.java) · [AuthTokenFilter.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/AuthTokenFilter.java)

- [ ] **A21 ★** Trace login from plaintext credentials to the response. ^a21

> [!answer]- Compare your answer
> Use HTTPS. POST signin binds a validated LoginRequest. AuthenticateController builds an unauthenticated UsernamePasswordAuthenticationToken. AuthenticationManager delegates to a supporting provider. In the usual DAO flow the provider obtains UserDetails and checks the supplied password through PasswordEncoder. On success the controller reads the principal username and signs a token. The response body is a plain token string.
>
> **Follow-up** · Why does the controller call authenticate here? This is explicit credential login. On protected history reads the bearer filter has already established identity before MVC.

- [ ] **A22** Why hash passwords with BCrypt? Where is the salt? ^a22

> [!answer]- Compare your answer
> A password verifier should be costly to guess offline. BCrypt combines a random salt and adjustable work factor with the password. The encoded value stores the information needed by matches. Re-encoding a password and comparing the strings is wrong because the salts differ. Benchmark the cost on the login hardware and throttle repeated attempts.

- [ ] **A23 ★** Draw the exact `GET /api/v1/content/history` path. ^a23

> [!answer]- Compare your answer
> Servlet filter chain → Spring Security chain → AuthTokenFilter reads Bearer, verifies signed claims and gets the username → CustomUserDetailService reads the user and builds authorities → authenticated token enters SecurityContextHolder → downstream authorization requires authentication → DispatcherServlet → ContentController → getHistory → repository → summary DTOs. The request context is cleared after handling.
>
> **Follow-up** · Where is the user ID? The signed subject is a username. The repository navigates through the history row's user.

- [ ] **A24** What does `addFilterBefore` actually guarantee? ^a24

> [!answer]- Compare your answer
> It positions AuthTokenFilter relative to the standard username/password filter order. It does not establish that form login runs for every request. OncePerRequestFilter controls repeated filtering within the relevant dispatch. Calling the next filter continues processing. Omitting that call stops normal dispatch.

- [ ] **A25 ★** What happens when the bearer token is invalid? ^a25

> [!answer]- Compare your answer
> Validation returns false or the filter catches an error and continues without establishing identity. On a protected route the downstream security decision invokes AuthEntryPointJwt for 401. A permitted route can still proceed. Distinguish a genuinely invalid token from a database outage in internal metrics.

- [ ] **A26** Why read a user after validating a signature? ^a26

> [!answer]- Compare your answer
> JwtUtil signs no roles. CustomUserDetailService uses findByUsername, builds a new Spring UserDetails with ROLE_ plus the database role and supplies current authorities. This is a read, with a per-request cost. It does not create a database user. A generation can also load a domain User later for the foreign key.

- [ ] **A27** Which account changes are actually checked? ^a27

> [!answer]- Compare your answer
> A missing user makes lookup fail. The three-argument Spring User constructor receives username, stored password and authorities. I see no custom disabled flag or password-version comparison here. A password change alone need not invalidate an existing token. Enforce an explicit account-status or token-version policy if required.

- [ ] **A28** How would you create an admin-only operation? ^a28

> [!answer]- Compare your answer
> Method security is enabled. On a proposed admin service operation require `@PreAuthorize("hasRole('ADMIN')")` with the usual ROLE_ convention or use hasAuthority with ROLE_ADMIN. Test anonymous, USER and ADMIN callers. A regular user's history still needs object-level access checks.

- [ ] **A29 ★** Alice knows Bob's history ID. Trace read and delete. ^a29

> [!answer]- Compare your answer
> Both detail and delete find the row by ID, compare its owner's username to the authenticated name, and throw RuntimeException on mismatch. The advice maps that to 500 despite a separate AccessDeniedException handler. Query by ID and owner together and return a consistent 404 for unavailable rows, or use a deliberate 403 policy. Verify Bob's row survives.


## JWT lifecycle and browser security

ai.pdf pp. 5–8 cover token structure and revocation. [[05 SpringBoot/01 My Learning SpringBoot/03 Phase 3 Security & Authentication/02 JWT/02 JWT Implementation|JWT Implementation]] gives a generic example. Apply the exact signed fields below.

**Code** · [JwtUtil.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/JwtUtil.java) · [WebSecurityConfig.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/WebSecurityConfig.java) · [AuthTokenFilter.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/security/AuthTokenFilter.java) · [auth.js](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/Frontend/js/auth.js) · [dashboard.js](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/Frontend/js/dashboard.js)

- [ ] **A30 ★** What is signed and what remains visible? ^a30

> [!answer]- Compare your answer
> For this compact signed token, the first two Base64URL segments carry a header and claims. An HMAC over those two encoded segments joined by a dot authenticates them. JwtUtil sets subject, issued-at and expiry, then uses signWith(key). Decoding reveals claims. Verification checks integrity and validity. Never put private content in them or assume a specific algorithm from the PDF alone.

- [ ] **A31** How long does this token last? What is parsed twice? ^a31

> [!answer]- Compare your answer
> The checked-in property is 900000 milliseconds, or 15 minutes, subject to runtime overrides. validateJwtToken and getUserFromToken both parse signed claims. Parse once into verified claims, then use the subject. Test clearly valid and expired timestamps with a controlled clock.
>
> **Follow-up** · For several APIs, pin allowed algorithms and validate issuer and audience against the intended service. Those additional claims are a proposal.

- [ ] **A32 ★** What is stateless if you still use PostgreSQL? ^a32

> [!answer]- Compare your answer
> Each request supplies its own bearer credential. The backend does not need a saved HTTP login session to recover identity. Users, drafts and authorization data remain stored. A shared session store is a viable alternative with simpler immediate invalidation. JWT trades session coordination for key distribution, expiry and revocation work.

- [ ] **A33 ★** An owner is demoted. Does their existing signature break? ^a33

> [!answer]- Compare your answer
> A role update changes a database row. It leaves the previously signed bytes intact. In a hypothetical token-only role design, stale OWNER can continue until expiry or invalidation. This filter reloads authorities, so a real role check can use the new role. The current content routes mostly ask for authentication and ownership.
>
> **Follow-up** · Separate three questions in order. Is the signature valid? Is the role current? Is this resource allowed?

- [ ] **A34 ★** How would you enforce demotion on the next sensitive call without querying the user table on every request? ^a34

> [!answer]- Compare your answer
> Proposed design. Use a strongly consistent authorization record per user for sensitive operations. Publish a new role or authorization version there before acknowledging demotion. Check that record on every protected decision requiring freshness, reject stale versions and fail closed if it is unavailable. Define how concurrent changes and recovery are serialized. Ordinary low-risk reads can follow a weaker policy.
>
> **Follow-up** · A TTL or asynchronous eviction leaves a stale window. If authoritative state cannot be consulted, promise a bounded delay instead of immediate enforcement.

- [ ] **A35** What if both access and refresh tokens are copied? ^a35

> [!answer]- Compare your answer
> Only access-token issuance is visible here. In a proposed rotation design store hashed refresh credentials with family and expiry, consume and replace atomically, and invalidate the family on detected reuse. A copied access token can still work until expiry unless checked against current state. Theft may stay invisible until reuse. Handle concurrent legitimate refreshes explicitly.

- [ ] **A36** Does logout revoke the token? What if the signing key changes? ^a36

> [!answer]- Compare your answer
> dashboard.js removes local storage. A previously copied token survives client logout. For selective revocation add a session or token identifier checked against expiring revocation state. For planned key changes sign with a new key and briefly accept known old keys. For compromise remove trust in the affected key and require reauthentication.

- [ ] **A37** What changes between HMAC and asymmetric signing? ^a37

> [!answer]- Compare your answer
> The current HMAC verification key can also mint tokens. That is manageable inside one trusted backend. With multiple independent verifiers, a private signing key and distributed public verification keys reduce signing authority. Both approaches need secure key storage, rotation and explicit trust policy.

- [ ] **A38 ★** Why disable CSRF and still configure CORS? ^a38

> [!answer]- Compare your answer
> The frontend explicitly adds Authorization. A browser does not automatically attach that bearer string on unrelated cross-site submissions. Reassess CSRF defenses if moving credentials to cookies. CORS controls browser cross-origin access. The config names origins, permits credentials and allows wildcard method and header lists. It cannot authorize a user.

- [ ] **A39** Postman works but the browser fails. What do you inspect? ^a39

> [!answer]- Compare your answer
> Compare exact origin including scheme and port. Inspect the OPTIONS preflight for the requested method, Authorization and Content-Type and the response allow headers. Then inspect the actual status. A preflight failure, an expired token and an upstream error require different fixes.

- [ ] **A40** Where is a JavaScript-readable token particularly risky here? ^a40

> [!answer]- Compare your answer
> auth.js stores the bearer in localStorage. Generated drafts use textContent, while history interpolates URL data into innerHTML. Construct nodes and assign textContent and title directly, validate URLs, limit third-party scripts and use a content security policy. Consider HttpOnly Secure cookies with appropriate SameSite and CSRF controls.


## JPA, SQL and transactions

ai.pdf pp. 3–4 and 8 cover relationships, N+1 and transactions. Revisit [[05 SpringBoot/01 My Learning SpringBoot/02 Phase 2 Spring JPA/03 JPQL And Query Method|JPQL And Query Method]] for derived queries.

**Code** · [ContentHistory.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/entity/ContentHistory.java) · [User.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/entity/User.java) · [ContentHistoryRepository.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/repository/ContentHistoryRepository.java) · [UserRepository.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/repository/UserRepository.java) · [ContentGenerationService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/ContentGenerationService.java)

- [ ] **A41 ★** Who owns the relationship? What prevents recursive JSON? ^a41

> [!answer]- Compare your answer
> ContentHistory holds the user_id join column. User.contentHistoryList uses mappedBy = user, so set the owning reference before saving. Both sides request lazy loading. JsonIgnore suppresses the user collection during serialization. Summary and detail DTOs control exposure independently and exclude the password hash.

- [ ] **A42** What happens when you delete a user? ^a42

> [!answer]- Compare your answer
> The mapping shown supplies no automatic cascade from User to its histories. Check actual foreign keys and nullability. Choose explicit deletion, retention with anonymization or refusal. Enforce the policy transactionally and test orphans and retained text. A Java association alone does not establish the database's delete behavior.

- [ ] **A43 ★** Does `findByUserUsername` eliminate N+1? How would you prove it? ^a43

> [!answer]- Compare your answer
> It filters by a related property. The list mapper reads ID, URL and creation time without navigating each owner. Filtering does not promise a fetch join. With multiple distinct owners, dereferencing lazy associations in a loop can cause additional selects. Clear the persistence context and count SQL at 1 and 50 rows. A shared owner may hide the problem.

- [ ] **A44** Why can a tiny history response still be slow? ^a44

> [!answer]- Compare your answer
> The repository loads entities including transcript and generated text, then maps them to small DTOs. Select only ID, URL and time. Use a bounded page ordered by created_at descending and id descending within user_id. Try a matching composite index and check a realistic query plan before keeping it.

- [ ] **A45** Does this code actually store LONGTEXT? What about timestamps? ^a45

> [!answer]- Compare your answer
> The mapping uses TEXT for all four long strings. The capacity and migration details depend on the engine. PrePersist assigns LocalDateTime.now on the application host. For cross-zone ordering use an agreed UTC instant and a stable tie-breaker. Test maximum input size and two writes sharing a timestamp.

- [ ] **A46 ★** Which parts of generation roll back together? ^a46

> [!answer]- Compare your answer
> The class requests read-only transactions. Generate and delete override that with writable transactions. A typical unchecked failure escaping the proxy can roll back database changes. An external API call already billed cannot be rolled back. Read-only is an optimization hint, so keep authorization independent.

- [ ] **A47** How would you shorten the transaction without losing the owner? ^a47

> [!answer]- Compare your answer
> Capture an authenticated stable owner ID, call providers outside the database transaction, then invoke a separate proxied writer bean that rechecks owner validity and saves in a short transaction. A direct call to another annotated method on the same instance normally bypasses proxy interception. Measure connection usage before asserting when a connection is held.

- [ ] **A48** Why use migrations when Hibernate already updates the schema? ^a48

> [!answer]- Compare your answer
> The checked-in setting is ddl-auto=update. For a growing shared database, review a versioned migration, add compatible columns first, backfill in batches, switch reads and then tighten constraints. Validate the mapping on startup. Parameter binding protects query values, while dynamic sort column choices still need an allowlist.


## RapidAPI, Gemini and reliability

[[Repurposer content workflow and failures|Repurposer content workflow and failures]] and ai.pdf pp. 2–5 already outline the happy path. Practise the failure boundaries here.

**Code** · [WebClientConfig.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/config/WebClientConfig.java) · [TranscriptApiResponse.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/dto/TranscriptApiResponse.java) · [TranscriptSegment.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/dto/TranscriptSegment.java) · [ContentGenerationService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/ContentGenerationService.java) · [GeminiService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/GeminiService.java) · [TranscriptService.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/service/TranscriptService.java) · [YoutubeUtil.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/utility/YoutubeUtil.java)

- [ ] **A49 ★** Which URLs can fool the video ID check? ^a49

> [!answer]- Compare your answer
> The matcher searches for v= or a slash followed by eleven allowed characters. It can find a substring on an unrelated host or take a prefix of a longer ID. Parse an HTTPS URI, allow approved hosts and route shapes, require an exact ID, then build a canonical URL. Test watch, short links, extra parameters, empty and overlong IDs.

- [ ] **A50** What exactly does RapidAPI receive and return? ^a50

> [!answer]- Compare your answer
> WebClientConfig supplies the transcript base. TranscriptService sends a GET to `/youtube/transcript` with URL, videoId, chunkSize 500, text false and language en, plus provider headers. It joins content segments and drops offsets and duration. A chunk parameter here does not enforce Gemini's input budget.

- [ ] **A51 ★** Why could a video with no subtitles still reach Gemini? ^a51

> [!answer]- Compare your answer
> The merge step has no explicit empty-transcript rejection. An empty list produces an empty string, while a missing body or content can throw. Reject unusable transcripts before generation. Distinguish unsupported captions from provider outage. Test both with stub responses and verify no paid follow-up or history write.

- [ ] **A52** Why use WebClient if the service blocks? ^a52

> [!answer]- Compare your answer
> The client offers fluent request construction and response conversion. Both services call block, so the caller waits. A slow provider can occupy MVC request threads. For low volume a bounded synchronous flow is simple. For long jobs limit concurrent provider calls and move work to a bounded worker pool.

- [ ] **A53 ★** Why can valid provider JSON still fail to produce a draft? ^a53

> [!answer]- Compare your answer
> There are two JSON layers. WebClient maps the provider envelope. GeminiService takes the first candidate and first part, strips code fences, then Jackson parses the text as a GeneratedContentResponse. A missing candidate, blocked output, extra prose or missing properties can break different stages. Validate the envelope and all required nonblank fields before save.

- [ ] **A54** How do you test quality beyond JSON syntax? ^a54

> [!answer]- Compare your answer
> Use short, technical, multilingual and noisy transcripts with reference facts. Score claim support, omissions, tone, length compliance and human edit time separately. Include a transcript containing irrelevant instructions. Treat captions as data, constrain outputs and render as plain text. Never grant the model access to credentials or automatic publishing.

- [ ] **A55** How would you handle a two-hour transcript? ^a55

> [!answer]- Compare your answer
> Estimate token use including instructions and reserved output. Split along time or topic boundaries, retain source offsets, summarize each part and merge while removing overlap. Check facts from the middle and end against the input. Measure additional requests, time and cost before deploying chunking.

- [ ] **A56** How would you handle provider 429, timeout and invalid input differently? ^a56

> [!answer]- Compare your answer
> Set a total deadline and per-call limits. Respect Retry-After when present and use bounded jittered retries for suitable transient failures. Reject invalid requests without retry. A timeout after a paid POST leaves the outcome uncertain. Track attempts and reconcile before duplicating spend. Open a circuit on sustained dependency failure.

- [ ] **A57 ★** Two tabs submit the same generation. What must be atomic? ^a57

> [!answer]- Compare your answer
> The disabled button helps one page only. Uniquely reserve owner plus idempotency key with a request fingerprint, then return the existing job for identical repeats. Reject key reuse for a different input. A worker must claim a job atomically. A crash after provider success still needs a recovery policy.

- [ ] **A58** What would you cache, and what would you never share? ^a58

> [!answer]- Compare your answer
> If permitted, key transcript cache entries by canonical video, language and revision with expiry. A generated result also depends on prompt version, model, settings and access scope. Keep owner history authorization on every read. Coalesce concurrent misses, meter per-user generation and measure saved provider calls.


## Frontend, tests and deployment

Use the browser and API as separate test boundaries. The earlier PDF gives a CORS story. Supply your own actual debugging evidence.

**Code** · [auth.js](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/Frontend/js/auth.js) · [dashboard.js](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/Frontend/js/dashboard.js) · [GlobalExceptionHandler.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/main/java/com/project/AI_Content_Repurposer/exception/GlobalExceptionHandler.java) · [AiContentRepurposerApplicationTests.java](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/src/test/java/com/project/AI_Content_Repurposer/AiContentRepurposerApplicationTests.java) · [Dockerfile](https://github.com/Mritunjay28/AI_Content_Repurposer/blob/feb6631b3f455c0e7f2ca47987125383ba648285/Dockerfile)

- [ ] **A59** Why does signin use `response.text()` and generate use `response.json()`? ^a59

> [!answer]- Compare your answer
> The auth controller returns a token string. Generation returns a structured DTO. A fetch promise can resolve for an HTTP error, so check response.ok first. A successful DELETE returns 204 and needs no JSON parser. Centralize expiry handling because history list errors can currently return silently.

- [ ] **A60** What if history response A arrives after the user clicks B? ^a60

> [!answer]- Compare your answer
> Capture a request sequence or abort the previous detail read. Apply a result only if it still matches the selected ID. Preserve loading and error states in finally. A browser abort does not guarantee the server stopped or that an upstream bill was avoided.

- [ ] **A61 ★** Which tests do you have evidence for, and which would you add first? ^a61

> [!answer]- Compare your answer
> The application test is a context smoke test. Add a security integration test with two real users and a signed credential, a service test with stub providers and a database test for owner filtering. Assert status, returned fields, absence of unauthorized writes and provider call counts. A mocked principal alone skips token parsing.

- [ ] **A62** What would you check when a deployment appears unhealthy? ^a62

> [!answer]- Compare your answer
> The current health test route requires authentication. Verify the probe path, status, port, datasource and key configuration without logging secrets. A minimal public liveness check can be separate from restricted readiness. The multistage Docker build skips test execution, so require a separate tested build before release.

- [ ] **A63** Which signals tell you where three minutes went? ^a63

> [!answer]- Compare your answer
> Correlate requests with a safe ID. Record transcript time, generation time, database time, queue delay if introduced, p50 and p95 completion, parse errors, quota failures and cost per usable draft. Mask provider URLs containing keys. Browser page analytics alone cannot measure a completed and accepted draft.

## Technical references

[Servlet filters](https://docs.spring.io/spring-security/reference/servlet/architecture.html) · [Password storage](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html) · [JWT validation](https://www.rfc-editor.org/rfc/rfc8725.html) · [Refresh token rotation](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2) · [CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html) · [Browser storage](https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html) · [Transaction propagation](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/tx-propagation.html)

[[07 Projects/03 Project coverage and sources|PDF and code comparison]] · [[07 Projects/02 Projects|Choose another project]]
