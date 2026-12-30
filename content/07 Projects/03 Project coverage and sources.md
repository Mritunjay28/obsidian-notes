---
share: true
---

# Project coverage and sources

[[07 Projects/02 Projects|Project index]] · [[07 Projects/07 Practical interview exercises|Practice exercises]] · Review dated 17 December 2026

The résumé defines the three projects. This guide compares your earlier material with the application code. Use **covered** for material worth recalling, **extend** for an existing concept applied to a new case, and **verify** for details where a memorized answer could overstate what the code establishes. These are topic-level judgments. A missed keyword in an extracted PDF is weak evidence of absence.

## Claims to verify before the interview

| Claim | What the reviewed source supports | Evidence to bring |
| --- | --- | --- |
| Repurposer uses MySQL | Current POM includes the PostgreSQL driver and the JDBC URL comes from configuration. | Active deployment's database engine and version history, with credentials hidden. |
| 9+ protected endpoints and RBAC | Nine application mappings counted, two public auth operations and seven behind authentication. Role authorities exist. The history service enforces ownership. | A deployed route inventory and a specific operation that changes outcome by role. |
| From 40+ minutes to under 3 | The workflow automates drafting. The repository alone cannot establish the time comparison. | Matched trials, editing included or excluded, sample size and quality criteria. |
| Shortener has 5+ REST APIs | Three product mappings plus a health check on GitHub main. | Additional implemented routes from the relevant revision if they exist. |
| 100+ URLs and production readiness | The project implements persistence, expiry, stats, limiting and redirects. | Successful creates by date, test exclusions, reliability data and incident recovery evidence. |
| 13+ Shortener tests | Seven service and six controller methods, plus a context test. | A dated report from the same revision before claiming they passed. |
| Event-driven financial analysis | An event condition triggers a synchronous service call. | Trace the HTTP calls and show where asynchronous messaging would enter a redesign. |
| Seven event categories and FinBERT | A pretrained sentiment path, a keyword taxonomy, explicit impact weights and separate fallback paths. | Show which mode produced a demo result and how performance was evaluated. |
| 15 holdings and $585M | The synthetic file reconciles to 585 in millions. | Show the four asset-class totals and one worked holding. |
| Audit trail and VaR | Stored result and detail rows support review. Some attribution and estimate fields are rebuilt or omitted on reload. | State the volatility proxy, limits, and what additional snapshots a reproducible run needs. |
| 21 JUnit tests | Five SpringBootTest classes contain 21 test methods. | Distinguish service-level assertions from isolated unit tests, and H2 from PostgreSQL. |

## Existing PDF material and what to add

### AI Content Repurposer

Your [ai.pdf](file:///C:/Users/mritu/Downloads/docs/ai.pdf) is a nine-page interview script. Use it to recall questions. Answers in it are practice material and do not establish a personal debugging story.

- **Covered, pp. 1–2** · Motivation, Spring choice, DTOs and the Generate click. **Extend** with [[07 Projects/04 AI Content Repurposer#^a04|A04]] for the endpoint inventory, [[07 Projects/04 AI Content Repurposer#^a14|A14]] for the exact workflow and [[07 Projects/04 AI Content Repurposer#^a17|A17]] for the distinction between declaring and applying validation.
- **Verify, p. 3** · The CORS origin list is explicit, while methods and headers use wildcards. TEXT appears in the entity. A derived query alone does not settle N+1. Work through [[07 Projects/04 AI Content Repurposer#^a38|A38]], [[07 Projects/04 AI Content Repurposer#^a43|A43]] and [[07 Projects/04 AI Content Repurposer#^a45|A45]].
- **Verify, pp. 3–4** · A missing caption response is not handled by a dedicated no-subtitles exception in the inspected path. The two HTTP clients block. A database transaction cannot undo a billed external call. Use [[07 Projects/04 AI Content Repurposer#^a46|A46]], [[07 Projects/04 AI Content Repurposer#^a51|A51]] and [[07 Projects/04 AI Content Repurposer#^a52|A52]].
- **Extend, pp. 4–5** · Injection, transactions, parsing, capacity, queues, cache and quotas already appear. Use [[07 Projects/04 AI Content Repurposer#^a47|A47]], [[07 Projects/04 AI Content Repurposer#^a53|A53]] and [[07 Projects/04 AI Content Repurposer#^a57|A57]] to explain a proxy boundary, a valid but incomplete model result and duplicate submission. The queue and cache are design ideas.
- **Verify, pp. 5–7** · The example payload includes optional claims. This project sets subject, issued-at and expiry. A fresh authority lookup does not by itself enforce account-disabling or password-change revocation. Cover [[07 Projects/04 AI Content Repurposer#^a26|A26]], [[07 Projects/04 AI Content Repurposer#^a27|A27]], [[07 Projects/04 AI Content Repurposer#^a30|A30]] and [[07 Projects/04 AI Content Repurposer#^a33|A33]].
- **Extend, pp. 7–8** · Revocation options are listed. [[07 Projects/04 AI Content Repurposer#^a34|A34]] through [[07 Projects/04 AI Content Repurposer#^a37|A37]] ask when a change takes effect, what an attacker can still use and which keys a verifier needs.
- **Verify, pp. 8–9** · Distinguish the current build from the deployment and MySQL résumé wording. [[07 Projects/04 AI Content Repurposer#^a03|A03]], [[07 Projects/04 AI Content Repurposer#^a05|A05]] and [[07 Projects/04 AI Content Repurposer#^a06|A06]] require your own evidence. The repository architecture guide also contains 21 earlier questions. Follow the source code if a proposed feature is described there as already working.

### URL Shortening Service

- **Covered** · [[Scaling the shortener and booking service|Scaling the shortener and booking service]] already explains duplicate inserts, lost counts, stale replicas and cache expiry. [[Java from buckets to concurrent requests|Java from buckets to concurrent requests]] explains shared state. The Shortener README lists endpoint, error, testing and deployment summaries.
- **Extend** · [[07 Projects/05 URL Shortening Service#^u08|U08]] derives collision probability. [[07 Projects/05 URL Shortening Service#^u20|U20]] checks the new health mapping. [[07 Projects/05 URL Shortening Service#^u27|U27]] combines expiry with a returned destination. [[07 Projects/05 URL Shortening Service#^u35|U35]] tests an interval boundary. [[07 Projects/05 URL Shortening Service#^u40|U40]] follows the retry header into the UI. [[07 Projects/05 URL Shortening Service#^u54|U54]] and [[07 Projects/05 URL Shortening Service#^u55|U55]] connect a repeatable race test and the Netlify rewrite to observable behavior.
- **Verify** · Use [[07 Projects/05 URL Shortening Service#^u02|U02]], [[07 Projects/05 URL Shortening Service#^u03|U03]] and [[07 Projects/05 URL Shortening Service#^u51|U51]] before quoting route, usage and test counts. Page analytics, shortened URLs and counted redirects measure three different events.

### Financial Risk Engine and Portfolio Stress Testing

- **Covered** · [Hackathon presentation](file:///C:/Users/mritu/IdeaProjects/Springboot/Hackathon/docs/presentation.pdf) pp. 1–4 introduce the pipeline, model, weights and triggers. Pages 5–6 give example losses and risk estimates. The repository jury guides already discuss model choice, ambiguity, bond and loan formulas, Java-to-Python calls and outages.
- **Extend** · [[07 Projects/06 Financial Risk Engine#^r11|R11]] traces the two input limits. [[07 Projects/06 Financial Risk Engine#^r13|R13]] computes confidence. [[07 Projects/06 Financial Risk Engine#^r23|R23]] separates fallback modes. [[07 Projects/06 Financial Risk Engine#^r26|R26]] identifies repeated scoring. [[07 Projects/06 Financial Risk Engine#^r41|R41]] and [[07 Projects/06 Financial Risk Engine#^r42|R42]] explain how branch order changes the waterfall.
- **Verify** · [[07 Projects/06 Financial Risk Engine#^r43|R43]] derives the slide estimates. [[07 Projects/06 Financial Risk Engine#^r49|R49]] and [[07 Projects/06 Financial Risk Engine#^r51|R51]] distinguish a trigger, a persisted signal and a completed run. [[07 Projects/06 Financial Risk Engine#^r52|R52]] checks historical attribution. [[07 Projects/06 Financial Risk Engine#^r54|R54]], [[07 Projects/06 Financial Risk Engine#^r60|R60]] and [[07 Projects/06 Financial Risk Engine#^r62|R62]] connect backend pagination and timeout behavior to the React UI.

## Reuse the theory notes

| Existing material | Starting point | Apply it here |
| --- | --- | --- |
| [[02 DBMS Complete.pdf|02 DBMS Complete.pdf]] | pp. 16–18, transactions, concurrency and indexes | Explain why an alias pre-check races and which index enforces uniqueness. |
| [[03 DBMS_Full_Notes.pdf|03 DBMS_Full_Notes.pdf]] | p. 24 and pp. 27–28 | Design the owner and timestamp index. Explain why a selective projection saves work. |
| [[02 Computer Network.pdf|02 Computer Network.pdf]] and [[03 Copy of Computer-Network-Boss-Sheet.pdf|03 Copy of Computer-Network-Boss-Sheet.pdf]] | Short PDF pp. 2–3 and longer guide p. 14 | Separate DNS and TLS setup from preflight, 302 and the destination request. |
| [[03 Complete OPERATING SYSTEMS.pdf|03 Complete OPERATING SYSTEMS.pdf]] and [[02 OS_Full_Notes.pdf|02 OS_Full_Notes.pdf]] | First PDF pp. 5–8 and second pp. 21–22 | Compare blocking an MVC thread, a critical section and a database row lock. |
| [[37 OOPS Complete course.pdf|37 OOPS Complete course.pdf]] and [[02 LLDDesign Pattern Boss sheet.pdf|02 LLDDesign Pattern Boss sheet.pdf]] | OOP pp. 3 and 6, design patterns pp. 5–6 | Swap a model provider or introduce a strategy for each asset class. |
| [[05 SpringBoot/01 My Learning SpringBoot/03 Phase 3 Security & Authentication/01 Basic/01 Spring Security Basics\|Spring Security Basics]], [[05 SpringBoot/01 My Learning SpringBoot/03 Phase 3 Security & Authentication/02 JWT/02 JWT Implementation\|JWT Implementation]], [[05 SpringBoot/01 My Learning SpringBoot/02 Phase 2 Spring JPA/02 JPA Mapping\|JPA Mapping]] | Filters, token parsing and entity associations | Rehearse a protected read, failed ownership check and lazy association inside a service transaction. |

## Source versions and limits

- [AI Content Repurposer · feb6631](https://github.com/Mritunjay28/AI_Content_Repurposer/tree/feb6631b3f455c0e7f2ca47987125383ba648285)
- [URL Shortening Service · 7bffcf9](https://github.com/Mritunjay28/URL_Shortner/tree/7bffcf91d8403487bb471462b7bf1ebc151a8239)
- [Financial Risk Engine · cc3d543](https://github.com/Mritunjay28/iiit-bhubaneswar-mritunjay-senapati-hackathon/tree/cc3d543eec7938baefebd661e67442f7af55a1f7)

Checked the three GitHub main heads against the local checkouts. The Risk Engine matched. The newer Repurposer revision changed HTML analytics and documentation. The newer Shortener revision also added the health controller and media. The local Repurposer User.java difference was whitespace.

Compared 158 locally tracked Java, Python, JavaScript, JSX, HTML, CSS and XML files with the saved hashes. Followed the main request, persistence, configuration, failure, UI and test paths. Searched 119 relevant vault Markdown notes, used the cached PDF text and checked matching file hashes, including the [résumé](file:///C:/Users/mritu/Downloads/docs/Mritunjay_Senapati_SDE_Resume.pdf). This was a static review. No project was started, no live API was called for testing and no project tests were run. Code links point to the reviewed commits. Access to private repositories may require GitHub sign-in.

[[07 Projects/02 Projects|Back to revision]]
