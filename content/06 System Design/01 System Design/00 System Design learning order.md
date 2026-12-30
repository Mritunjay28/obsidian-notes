---
share: true
---

Start after Java/OOP, basic databases and HTTP. For fresher interviews, aim to explain trade-offs and draw a small design; depth can grow with practice.

1. Low-level design: revisit classes, interfaces, composition and responsibilities in Java. Use the LLD notes and PDF to study patterns; apply each idea to a small example.
2. System Design Basics 1–3: single-server setup, adding databases and multiple servers, then choosing a database. Trace a request and identify bottlenecks.
3. Continue with vertical versus horizontal scaling, then load balancing and replication. Explain availability, read/write routing and trade-offs.
4. Study caching and CDN, then stateful versus stateless services and data centres. Discuss latency, stale data and failure scenarios

> [!warning] ==Corrected== · Revision sequence
> The guide separates fundamentals from intermediate designs. Estimate traffic before choosing a feed or limiter architecture so the scale assumptions can be challenged.

^review-fix

5. Finish Basics 11–14: message queues, logging and metrics, database scaling and sharding, then normalization versus denormalization. Connect each to a concrete need and trade-off.
6. Practice: design a small URL shortener or another project. State requirements, sketch components and data flow, justify choices and identify a bottleneck and improvement.
7. Intermediate: back-of-the-envelope estimation and QPS first; then work through the news feed and rate limiter examples, following their steps and explaining the choices. Revisit these after the basics rather than treating them as prerequisites.

[[Non-DSA review register|Review register]]

> [!tip] Folder order
> Read 01 LLD, then 02 System Design Basics. In 03 System Design Intermediate start with the two estimation notes, then 03 Design News Feed System and 04 Design Rate Limiter. Finish with [[06 System Design/01 System Design/04 Booking design and failure drills|Booking design and failure drills]].
