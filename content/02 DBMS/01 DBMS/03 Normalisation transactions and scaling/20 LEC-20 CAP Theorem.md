---
share: true
---
1. Basic and one of the most important concept in Distributed Databases.
2. Useful to know this to design efficient distributed system for your given business logic.
3. Let’s first breakdown CAP
	1. Consistency here means linearizability. Operations appear atomic and respect real-time order.
	2. Availability requires each request to a non-failing node to eventually complete with a valid response.
	3. A partition can prevent messages between groups of nodes from arriving.
4. What does the CAP Theorem says,
5. During a partition a system cannot guarantee both linearizability and availability. Consider two sides after one acknowledges a write.
	1. If both sides must answer reads, the isolated side may return old data.
	2. CA describes both guarantees when communication works. It cannot guarantee both during a partition.
	3. CP can reject or delay operations on a side lacking a quorum.
	4. AP keeps serving but needs a reconciliation policy. Classify operations and configurations, not entire product families.
![[Pasted image 20260709165322.png|Pasted image 20260709165322.png]]

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
