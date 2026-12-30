---
share: true
---

for high level design main question 
- where to put rate limiter ? (generally server side )
- rate limiter algo
- high level architecture

where to put rate limiter ? 
![[Pasted image 20261014191815.png|Pasted image 20261014191815.png]]
![[Pasted image 20261014191919.png|Pasted image 20261014191919.png]]

> [!warning] ==Corrected== · Gateway deployment
> A gateway may be managed or self-hosted. The deployment choice affects who maintains availability and quota coordination.

we can also use API gateway, managed or self-hosted, that support many more things including rate limiter like ip whitelisting ,authentication , etc...

so which to use server side or gateway side for rate limiter ?
depends :
- current stack of service
- is programming language efficient ?
- rate limiting algo which suits the business
- is have not time and resource then use commercial api gateway .


## RATE LIMITING ALGOS :

1. Token Bucket Algo :
	- widely used and simple 
	- used by amazon ,stripe ,etc..
	- takes 2 param bucket size and refill rate .
	![[Pasted image 20261014192947.png|Pasted image 20261014192947.png]]
	![[Pasted image 20261014192908.png|Pasted image 20261014192908.png]]
	- so how many buckets ?
	- -> depend on rate limiting rule EG:
		- different API endpoint : different buckets (3 API then 3 Buckets)
		- Throttle based on IP address : 1 Bucket per IP address
		- System allow max 10000/sec request then A global bucket shared by all requests .
	- PROS : 
		- simple
		- request can go as long as have token 
	- CONS :
		- bucket size and token refill rate tuning is challenging .
		- send packets at an average rate .
2. LEAKING BUCKET ALGO :
	- It have constant rate out flow .
	- used by shopify (for constant processing flow)
	- use FIFO![[Pasted image 20261014194350.png|Pasted image 20261014194350.png]]
	- have to params Bucket size(it is equal to Queue size), Outflow rate(No of request at fixed rate )
	- PROS:
		- Memory efficient , limited queue size
		- stable outflow rate 
	- CONS:
			- Takes 2 parameter , tuning is challenging just like token bucket deciding k is hard.
3. Fixed Window Counter Algorithm :
	- Terms : 
		1. Timeline - Fixed time Window 
		2. Each Window have a counter 
		3. counter increments +1 per requests
		4. counter reach threshold - new requests are dropped - Until new window starts 
	- ![[Pasted image 20261014195735.png|Pasted image 20261014195735.png]]
	- but have problem when request arrive around the edges of window 
	  ![[Pasted image 20261014195849.png|Pasted image 20261014195849.png]]
	- from 2:00:30 to 2:01:30 we have 1 min window but have 10 requests.
	- PROS:
		- Easy to understand and implement
	- CONS :
		- Traffic burst at edges of a window causes more requests than the threshold . 
4. Sliding Window Log Rate Limiter Algo:
	- It is solution of fixed window counter algo 
	- We keep timestamp of accepted request and for each new request we find require time window then remove any outdated timestamps logs then if less than threshold then add new requests. 
	- in this the discard request timestamp is not added to logs .wrong in image ![[Pasted image 20261014200634.png|Pasted image 20261014200634.png]]
	- PROS :
		- Accurate 
		- Will not exceed threshold
	- CONS :
		- High Memory Overhead as logs for every accepted request.


## High-level architecture

> [!note] Added · Fresher review 2026
> Client → gateway → identify caller and route → atomic quota check → service or HTTP 429 with Retry-After when known. An edge IP limit can run before authentication. Apply a separate user quota after authentication.
>
> Token bucket of capacity 5 refills at 2/s. Five requests at once pass. The sixth waits 0.5 s for a token. On each request set tokens to min(capacity, old + elapsed × rate), update time and debit one only if available. Use a shared atomic operation across instances and a consistent clock. Expire idle keys after they could fully refill.
>
> Two independent servers each allowing 5 can admit 10. Test concurrency at the boundary. On store failure, choose a conservative local allowance for low-risk reads or deny expensive operations. Monitor rejection rate, backend latency and false positives for shared IPs.

[[Non-DSA review register|Review register]]
