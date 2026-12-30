---
share: true
---

Rate Limiter : In network system it is something we used to control the rate of traffic sent by client or service.
Whereas In HTTP World it limits the no of client requests allowed to be sent over a specified period . 


Benefit of rate limiter :

> [!warning] ==Corrected== · Limits of throttling
> Rate limiting can reduce excess requests. A flood can still exhaust upstream network capacity before application-level limits run.

- Mitigate some denial-of-service traffic. Volumetric attacks may still saturate links : blocking excess intentional or unintentional requests .
- Reduce costs : limit request = few servers + more resources for high priority APIs , important if use 3rd party APIs 
- Reduces overload risk : filter excess requests , cause by bots or user misbehavior 

Now Questions :

1. What type of rate limiter ?
	- client side rate limiter 
	- server side rate limiter - generally 
2. Limit API Based on what ?
	- IP
	- user-ID
	- other property
	- generally mix
3. what is scale of system ?
	- startup 
	- big corporation 
	- generally able to handle large no of request
4. will system work in distributed system ? => Generally yes .
5. should we have rate limiter as separate service or should implement in application code ?        ( mostly on us ).
6. do we have to inform user that they are throttled ? (generally yes).


so now requirement from questions :
- limit excess request 
- large user base (so not slow response time , use little memory, high fault tolerance )
- exception handling(informing user)
- distributed rate limiter (share across multiple servers)

[[Non-DSA review register|Review register]]
