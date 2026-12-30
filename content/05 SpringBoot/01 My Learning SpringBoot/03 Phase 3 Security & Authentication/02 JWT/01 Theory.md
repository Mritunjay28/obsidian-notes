---
share: true
---

Basic authentication sends credentials on requests over TLS. Session creation depends on configuration. Browser-managed sessions can scale through shared storage or sticky routing with a failover plan.

## Signed bearer token alternative
![[Pasted image 20251222161314.png|Pasted image 20251222161314.png]]
![[Pasted image 20251222161436.png|Pasted image 20251222161436.png]]

JWT = **JSON Web Token**

This example uses a signed JWT whose claims are readable. JWT can also use encryption.

Structure:
`header.payload.signature`

Decoded:
`// header { "alg": "HS256", "typ": "JWT" }  // payload {   "sub": "userId",   "email": "a@b.com",   "roles": ["USER"],   "iat": 1700000000,   "exp": 1700003600 }`

Signature = proof the payload was not tampered with.
**Key interview line**
> Verifying a signed JWT protects integrity. Its signature alone provides no confidentiality.

If sensitive data is inside JWT, you already messed up.

We remove the _server dependency_.
Instead of storing authentication state on the server, we:
1. Authenticate the user once (POST /login).
2. Generate a **token** (JWT) — a digitally signed string that says:
    `{   "sub": "username",   "role": "ROLE_USER",   "iat": 1720000000,   "exp": 1720003600 }`
3. Send this token back to the client (frontend, mobile app, Postman, etc.).
4. Client stores it (in local Storage or headers).
5. For every new request → client attaches the token in header:
    `Authorization: Bearer <token>`
6. Server **verifies the token signature** (no DB hit needed) and extracts the user info from it.

## ⚙️ How JWT Works Internally

A JWT has 3 parts (separated by dots):

`xxxxx.yyyyy.zzzzz`
![[Pasted image 20251018140201.png|Pasted image 20251018140201.png]]

1. **Header** – algorithm info (e.g. HS256)
2. **Payload** – user data (claims)
3. **Signature** – a hash using secret key to ensure it wasn’t modified

When server receives it, it verifies the signature using the same secret key.
![[Pasted image 20251018140239.png|Pasted image 20251018140239.png]]
![[Pasted image 20251018140315.png|Pasted image 20251018140315.png]]
## 🔐 Flow in  Spring Boot App

Here’s what happens step by step:

### 🔸 1. Client calls `/login`
- Sends username & password in request body.
- Controller/Service authenticates user via `AuthenticationManager`.
- If valid, we generate a JWT and send it back.
### 🔸 2. Client stores JWT
- The frontend/Postman keeps the token.
- No session stored on server.
### 🔸 3. Client calls `/user/**` or `/admin/**`
- Sends request with header:
    `Authorization: Bearer <jwt-token>`
- Our **JWT Filter** intercepts every request:
    - Extracts the token.
    - Validates it.
    - Builds a `UsernamePasswordAuthenticationToken` object (sets user in Security Context).
- Controller executes as authenticated user.
### 🔸 4. If token invalid/expired → 401 Unauthorized
- Filter blocks access.
- User must log in again to get a new token.

![[Pasted image 20251222161639.png|Pasted image 20251222161639.png]]
![[Pasted image 20251018140512.png|Pasted image 20251018140512.png]]
![[Pasted image 20251018140707.png|Pasted image 20251018140707.png]]


High level flow 
- User logs in with username/password
- Backend verifies credentials
- Backend creates JWT and signs it
- Client stores JWT (usually Authorization header)
- Client sends JWT on every request
- Backend verifies signature + expiry
- Backend extracts user info
- Spring Security authorizes request
## 🧠 Why JWT Is So Popular

✅ Stateless — no session memory  
A service may still consult storage for current roles, revocation or ownership.
✅ Works great with mobile & frontend apps  
Standardized token format. Consumers must agree on validation rules.

![[Pasted image 20251222162035.png|Pasted image 20251222162035.png]]


Flow to create 
![[Pasted image 20251222183909.png|Pasted image 20251222183909.png]]

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
