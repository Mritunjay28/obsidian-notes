---
share: true
---
2 main features we have to make :
	- Feed Publishing 
	- News  Feed Retrieval

![[Pasted image 20260711121152.png|Pasted image 20260711121152.png]]

![[Pasted image 20260711121307.png|Pasted image 20260711121307.png]]
> [!note] Added · Fresher review 2026
> Publish with an authenticated principal from the Authorization header over TLS. Commit the post and an outbox record. Workers distribute post IDs to ordinary followers, deduplicating by recipient and post. Pull high-fanout accounts on read to avoid a write spike.
>
> Merge by descending (created_at, post_id) using a cursor. Recheck visibility after blocks, deletions or privacy changes even on cache hits. Test a duplicate delivery, delayed worker and a post deleted between pages. Measure publish-to-visible lag and retrieval p95 separately.
