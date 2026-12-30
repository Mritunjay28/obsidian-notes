---
share: true
---

![[Pasted image 20251222152533.png|Pasted image 20251222152533.png]]
![[Pasted image 20251016180840.png|Pasted image 20251016180840.png]]

- **Authentication** → verifying _who_ you are (login). The process of verifying user identity (username , password)
- **Authorization** → checking _what_ you can do (access control). the process of grant or deny access to specific resource or action based on authenticated user roles and permissions.
![[Pasted image 20251222152638.png|Pasted image 20251222152638.png]]
### Basic

![[Pasted image 20251016180712.png|Pasted image 20251016180712.png]]
![[Pasted image 20251016181403.png|Pasted image 20251016181403.png]]
![[Pasted image 20251222160425.png|Pasted image 20251222160425.png]]
![[Pasted image 20251222160510.png|Pasted image 20251222160510.png]]
![[Pasted image 20251222160711.png|Pasted image 20251222160711.png]]

Spring Security uses the first matching security filter chain for a servlet request. The JWT filter below is specific to this example.

It checks:
1. Is there a valid authentication?
2. Does this user have permission to access this endpoint?
Then it either:
- lets the request proceed, or
- blocks it with a 401/403.

The entire request lifecycle works:

`Request -> Security Filter Chain  -> JwtAuthFilter (validates token)  -> SecurityContextHolder (stores authenticated user) -> Controller executes`

If token invalid → request stops → 401 Unauthorized.

| Component                | Purpose                                     |
| ------------------------ | ------------------------------------------- |
| `SecurityFilterChain`    | Defines which endpoints need protection     |
| `AuthenticationManager`  | Validates credentials                       |
| `AuthenticationProvider` | Actual login logic (DB, in-memory, etc.)    |
| `UserDetailsService`     | Loads user data (username, roles, password) |
| `PasswordEncoder`        | Hashes and validates passwords              |
| `SecurityContextHolder`  | Stores user info for current request        |

### 🧩 Stateful Authentication (Session-based)

In older web apps:
- After login, the server creates a session in memory and gives the browser a cookie.
- On every next request, the browser sends that cookie → server matches it → user stays logged in.
Problem:
- Not scalable (server stores sessions for everyone).
- Doesn’t work well across microservices or stateless APIs.

### 🧩 Stateless Authentication (Token-based)

Modern APIs use **JWT tokens**:

- After login, the server generates a signed **token**.
- The client (frontend or Postman) stores it (usually in localStorage).
- For every request, the client sends:
    `Authorization: Bearer <token>`
- Server verifies the token using a secret key → if valid → user is authenticated.

✅ No server-side session needed.  
✅ Works perfectly for REST APIs and distributed systems.

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
