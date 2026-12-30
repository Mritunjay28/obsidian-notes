---
share: true
---

> [!note] Added · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Trace one cold request
Use [[03 Copy of Computer-Network-Boss-Sheet.pdf#page=7|addressing]], [[03 Copy of Computer-Network-Boss-Sheet.pdf#page=13|DNS]] and [[03 Copy of Computer-Network-Boss-Sheet.pdf#page=16|browser walkthrough]]. Assume a fresh HTTPS connection over TCP. A cache, service worker or pooled connection can remove steps.

1. Parse scheme, hostname, port and path. A recursive resolver can reuse cached records until expiry. On a miss it can follow root → TLD → authoritative referrals. A and AAAA give addresses. DNS can use TCP too.
2. For 192.168.10.77/26 the mask ends in 192. Blocks start every 64, so the network ends in 64, broadcast in 127, ordinary hosts 65–126. A host at .130 is off-link. Look up the route, then resolve the local gateway’s MAC using ARP for IPv4. The frame targets that gateway, the packet still targets the remote IP before any translation. IPv6 uses neighbor discovery. The usual subtract-two shortcut has exceptions such as /31 point-to-point links.
3. SYN, SYN-ACK, ACK establish sequence numbers. TCP delivers an ordered byte stream or reports failure. One write need not equal one read. Receiver window protects buffer capacity, congestion control limits load on the path. Effective outstanding data is constrained by both. UDP preserves datagrams with no built-in retry. Latency depends on the application and network.
4. In a typical certificate-based TLS 1.3 handshake the client validates trust and hostname, the server proves possession of its key, and both derive traffic keys. The certificate itself does not encrypt each request. HTTP/3 instead uses QUIC over UDP with TLS integrated. See [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446).
5. Send method, target, headers and optional body. Follow the request through proxy, service and database. A cached response can avoid the origin. TCP acknowledgment says nothing about whether the business transaction committed.

## Diagnose without guessing
- Name lookup fails → inspect resolver and records before debugging Spring. Connection refused → inspect address, port and listener. Certificate mismatch → verify hostname and certificate configuration.
- HTTP 502 indicates an invalid upstream response at a gateway. 504 indicates an upstream timeout. A timeout after POST leaves commit status unknown. Reconcile via operation ID before retrying.
- Exercise: draw two consecutive requests. Explain why DNS TTL and HTTP Cache-Control govern different caches. Repeat for a reused connection and an expired DNS entry. Compare your explanation with pages 21–29.

