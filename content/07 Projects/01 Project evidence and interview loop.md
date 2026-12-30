---
share: true
---

> [!note] Added · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Choose a primary project
Open [[07 Projects/02 Projects|Project index]] → [[07 Projects/03 Project coverage and sources|Project coverage and sources]] → one full project → [[07 Projects/07 Practical interview exercises|Practical interview exercises]]. Treat the earlier source review as a dated snapshot. No live repository or deployment is assumed.

| Project | Trace aloud | Reproduce before claiming |
|---|---|---|
| [[07 Projects/04 AI Content Repurposer\|AI Content Repurposer]] | Principal → validation → generation → saved history | Use two accounts to test ownership. Record invalid model output, timeout and retry behavior. Confirm active database separately from driver dependencies. |
| [[07 Projects/05 URL Shortening Service\|URL Shortening Service]] | Creation → uniqueness check → redirect → expiry | Race two creates, trace one cache miss and one expired link. Distinguish route count, test count and successful runs. |
| [[07 Projects/06 Financial Risk Engine\|Financial Risk Engine]] | Input → model or fallback → weight → score → decision | Recalculate a borderline score. Identify model version, fallback and threshold. A synchronous call triggered by an event does not establish asynchronous delivery. |

## Evidence record
Copy this block into a private working note before filling in sensitive details. Keep credentials, identifiers, user data and raw logs out of shareable notes.

- Revision and environment, date, build command and test report
- One feature I implemented and one limitation outside my responsibility
- Input, expected output, observed output and a redacted reproduction
- For a performance claim, define the baseline, hardware, sample size, warm-up, cache state, distribution, failures and quality criteria. Compare identical inputs. Report median and p95 alongside the sample count.
- Draw one proposed change in a different color from deployed behavior. Explain how to roll it back.

## Mock round
Take 90 seconds for user problem, personal contribution, one trade-off and evidence. Spend five minutes drawing the request path. Then demonstrate one failure and its recovery. Finish with a concrete learning example using situation, task, action and result. Prepare separate stories about debugging, feedback and disagreement. If the evidence is missing, say what remains unverified.

Use [[Nexicat study index|Nexicat study index]] as a dated rehearsal. For a new role, reorder prompts against its job description. Revisit missed questions the next day, after three days and after a week. Record the failure and a new counterexample rather than marking a topic complete after rereading.

