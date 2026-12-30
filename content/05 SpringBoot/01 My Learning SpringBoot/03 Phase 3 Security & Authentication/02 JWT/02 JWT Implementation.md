---
share: true
---

1) Configure the selected library with expiration and externally supplied keys appropriate for the chosen algorithm. Use a supported key generator and secure key store. A character count alone is insufficient.
   ![[Pasted image 20251226181226.png|Pasted image 20251226181226.png]]
2) Create User Entity : have @getter, @setter ,@entity ,@AllArgsConstructor , @NoArgsConstructor
   with id(@Id , @GeneratedValue(strategy = GenerationType.identity)),
   username(@Column(unique=true)),
   password
   ![[Pasted image 20251226181245.png|Pasted image 20251226181245.png]]
3) make user repo with findbyusername , existsByUsername
   ![[Pasted image 20251226181300.png|Pasted image 20251226181300.png]]
4) make security package
5) Create JwtUtil with @Component,@Slf4j in security folder
	1. inject jwt secret key and expiration using @Value (value must be import from spring Framework not Lombok)
	2. Have Post construct to initialize Key variable of Secret Key type using this.key = and use hmacShaKeyFor algo 
	3. make a generate Token method  with subject,issueAt,expiration,signwith,compact
	4. make getusernamefromtoken in which we parse jwt and verifywithkey,parseSignedClaims,,getpayload,getsubject
	5. make validatejwttoken method in which we try to parse and verify else throw error 
	6. ![[code.png|code.png]]
6. make an class named  CustomUserDetailsService which implements UserDetailsService in service folder
	1. override loadUserByUsername and have userrepository object using constructor injection
	2. in loaduserbyusername method have User of User entity we created if user not exist throw error
	3. Return UserDetails with username, encoded password and authorities. Email is not the password field.
	4. ![[code11.png|code11.png]]
7. make an class name AuthEntryPointJwt - to handle unauthorized request in security folder
	1. have @Component and override commence method
	2. we will send response with send Unauthorised error with 401 code 
	3. ![[code12.png|code12.png]]
8. make AuthTokenFilter - our own filter in security folder 
	1. this class extens OncePerRequestFilter and override do filter method
	2. have @Component ,@Slf4j 
	3. have jwtutil and customeruserservice class object with autowire 
	4. we try to parseJwt and make method to do it 
	5. If the bearer header is absent, continue to authorization so public routes work. Reject invalid presented credentials with 401. Verify expected issuer, audience, signature and time bounds before trusting claims.
	6. if validate get username from token 
	7. fins userdetail from username 
	8. make a Username Password Authenticator new object and pass UserDetail,credential(null for know),and authorities
	9. in this authenticated token we setdetaila s new webAuthenticateDetails and build it using request 
	10. set securityContextHolder getcontext and setauthentication of authentication token 
	11. if successful then filterchain.dofilter to move to next filter in chain
	12. ![[code13.png|code13.png]]
9. make websecurityconfig class in security folder 
	1. have @Configuration
	2. have CustomUserDetailService and AuthEntryPointjwt objects with autowire
	3. Register one filter instance at the intended position and avoid double servlet registration.
	4. have bean of AuthenticationManager 
	5. have a bean of passwordEncoder 
	6. have bean of securityFilterChain which take httpsecurity , in this add our filter before usernamepasswordAuthentication filter and http.build
	7. ![[code14.png|code14.png]]
10. make signup and signin controller 
	1. Encode the password once at signup. At login the authentication provider checks matches(raw, encoded). Never compare freshly salted encodings. Assign allowed roles on the server.
	2. ![[code15.png|code15.png]]
11. ![[Pasted image 20251222183909.png|Pasted image 20251222183909.png]]
12. ![[JWT.png|JWT.png]]




# Spring Security + JWT Flow Notes

# Dependency Order

```text
PasswordEncoder
↓
CustomUserDetails
↓
CustomUserDetailsService
↓
AuthenticationManager
↓
JWT Service
↓
JWT Filter
↓
SecurityConfig
```

---

# 1. PasswordEncoder

Problem:  
When user registers, we should NOT store raw password in DB.

Bad:

```text
123456
```

Good:

```text
$2a$10$asdkjhasdk...
```

Need hashing.

Spring provides:

```java
BCryptPasswordEncoder
```

Code:

```java
@Configuration
public class SecurityBeansConfig {

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
```

Flow:

```text
raw password
↓
PasswordEncoder.encode()
↓
hashed password stored in DB
```

---

# 2. Register Logic

Register flow:

```text
request
↓
check existing email
↓
hash password
↓
create user
↓
save user
```

Need:

- UserRepository
- PasswordEncoder

Register does NOT use:

- JWT
- AuthenticationManager
- JWT Filter

Because user is only creating account.

---

# 3. Login Problem

User sends:

```json
{
  "email":"master@gmail.com",
  "password":"123456"
}
```

Goal:

```json
{
  "token":"eyJ..."
}
```

Need authentication system.

---

# Login Flow

```text
POST /auth/login
      ↓
AuthController
      ↓
AuthService.login()
      ↓
      AuthenticationManager.authenticate(UsernamePasswordAuthenticationToken(username,password))
      ↓
DaoAuthenticationProvider
      ↓
CustomUserDetailsService
      ↓
UserRepository.findByEmail()
      ↓
CustomUserDetails
      ↓
PasswordEncoder.matches()
      ↓
Authenticated
      ↓
JwtService.generateToken()
      ↓
Token returned
```

---

# 4. CustomUserDetails

Spring Security does NOT understand our User entity directly.

Our User entity:

```text
id
name
email
password
role
```

But Spring Security expects:

```text
username
password
authorities
```

So we create adapter class:

```java
CustomUserDetails implements UserDetails
```

Purpose:

```text
Convert our User → Spring Security UserDetails
```

Important methods:

```java
getUsername()
```

Returns:

```text
email
```

because login uses email.

```java
getPassword()
```

Returns:

```text
hashed password from DB
```

```java
getAuthorities()
```

Returns:

```text
ROLE_USER
ROLE_ADMIN
```

using:

```java
SimpleGrantedAuthority
```

Flow:

```text
User entity
↓
CustomUserDetails
↓
Spring Security compatible user
```

---

# 5. CustomUserDetailsService

Purpose:

```text
Load user from database
```

Spring Security asks:

```text
"Given username/email, fetch user"
```

We implement:

```java
UserDetailsService
```

Method:

```java
loadUserByUsername(String username)
```

In our project:

```text
username = email
```

Flow:

```text
email
↓
UserRepository.findByEmail()
↓
User entity
↓
CustomUserDetails
↓
return to Spring Security
```

Important:  
This class does NOT:

- generate JWT
- compare passwords
- authenticate user

It ONLY loads user from DB.

---

# 6. AuthenticationManager

Purpose:

```text
Authenticate credentials
```

We pass:

```java
new UsernamePasswordAuthenticationToken(
    email,
    password
)
```

Important:  
At this stage:

```text
authenticated = false
```

This object is only:

```text
credentials container
```

Then:

```java
authenticationManager.authenticate(...)
```

Spring internally:

```text
loads user
↓
compares passwords
↓
returns authenticated object
```

Password comparison:

```java
PasswordEncoder.matches(raw, encoded)
```

If invalid:

```text
BadCredentialsException
```

If valid:

```text
authenticated Authentication object
```

---

# 7. JwtService

Purpose:

```text
Generate and validate JWT
```

JWT contains:

- username/email
- issue time
- expiration
- signature

JWT structure:

```text
header.payload.signature
```

Flow:

```text
authenticated user
↓
JwtService.generateToken()
↓
JWT token
```

JwtService responsibilities:

- generateToken()
- extractUsername()
- validateToken()
- check expiration

It should NOT:

- query database
- authenticate passwords

---

# 8. JWT Filter

Purpose:

```text
Authenticate future requests using token
```

Request:

```http
GET /tasks
Authorization: Bearer eyJ...
```

Flow:

```text
JwtAuthFilter
↓
Read Authorization header
↓
Extract token
↓
JwtService.extractUsername()
↓
CustomUserDetailsService.loadUserByUsername()
↓
JwtService.validateToken()
↓
Create authenticated UsernamePasswordAuthenticationToken
↓
SecurityContextHolder.setAuthentication()
↓
Continue request
```

Important:  
After:

```java
SecurityContextHolder.getContext()
    .setAuthentication(authToken)
```

Spring considers request authenticated.

---

		# 9. SecurityConfig 

Purpose:

```text
Define security rules
```

Rules:

```text
/auth/** → public
/tasks/** → authenticated
/admin/** → ADMIN role
```

JWT apps use:

```text
STATELESS session policy
```

Meaning:

```text
every request must carry JWT
```

JWT filter added:

```java
.addFilterBefore(jwtAuthFilter,
    UsernamePasswordAuthenticationFilter.class)
```

Meaning:

```text
JWT authentication runs before Spring auth filter
```

---

# 10. Authentication vs Authorization

Authentication:

```text
Who are you?
```

Handled by:

- AuthenticationManager
    
- JWT validation
    
- UserDetailsService
    

Authorization:

```text
What are you allowed to do?
```

Handled by:

- roles
    
- authorities
    
- SecurityConfig
    

Example:

```text
ROLE_ADMIN → access admin routes
ROLE_USER → denied admin routes
```

---

# Full Protected Request Flow

```text
Client Request
↓
SecurityFilterChain
↓
JwtAuthFilter
↓
Extract token
↓
Validate token
↓
Load user
↓
Set SecurityContextHolder
↓
Authorization check
↓
Controller
↓
Service
↓
Repository
↓
Database
↓
Response
```

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
