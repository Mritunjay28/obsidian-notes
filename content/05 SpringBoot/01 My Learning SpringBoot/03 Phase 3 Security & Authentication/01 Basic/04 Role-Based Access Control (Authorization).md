---
share: true
---

we’ll:
1. Restrict endpoints based on roles
2. Add **method-level security** (`@PreAuthorize`)

In controller have all mapping differently like for public ,user ,admin. 
In `SecurityConfig` change thing according 
```
.authorizeHttpRequests(auth -> auth
                .requestMatchers("/public/**").permitAll()
                .requestMatchers("/user/**").hasRole("USER")
                .requestMatchers("/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated()
            )
```
You’ll get `401` if not logged in, and `403` if you’re logged in but don’t have the right role

but user -> allow to see public and user , Admin -> allow to see admin and public 
to allow admin see user also we need set hierarchy or add multiple role which are allow to access it

```
@Configuration  
@EnableMethodSecurity  
public class SecurityConfig {  
  
    // 1️⃣ Define role hierarchy    @Bean  
    public RoleHierarchy roleHierarchy() {  
        String hierarchy = """  
            ROLE_ADMIN > ROLE_USER            """;  
        return RoleHierarchyImpl.fromHierarchy(hierarchy);  
    }  
  
    // 2️⃣ Bridge hierarchy to granted authorities mapping (modern approach)    @Bean  
    public GrantedAuthoritiesMapper authoritiesMapper(RoleHierarchy roleHierarchy) {  
        return new RoleHierarchyAuthoritiesMapper(roleHierarchy);  
    }  
  
    // 3️⃣ Define security filter chain    @Bean  
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {  
        http  
                // Keep default CSRF protection for browser credentials.
                .authorizeHttpRequests(auth -> auth  
                        .requestMatchers("/entry/public/**").permitAll()  
                        .requestMatchers("/entry/user/**").hasRole("USER")  
                        .requestMatchers("/entry/admin/**").hasRole("ADMIN")  
                        .anyRequest().authenticated()  
                )  
                .httpBasic(Customizer.withDefaults());  
        return http.build();  
    }  
  
    // Optional: AuthenticationManager bean (useful later for JWT)  
    @Bean  
    public AuthenticationManager authenticationManager(AuthenticationConfiguration configuration) throws Exception {  
        return configuration.getAuthenticationManager();  
    }  
}
```

```
.requestMatchers("/entry/user/**").hasAnyRole("USER", "ADMIN")
```

### Method-Level Security
Right now, all security checks are done at the **endpoint level** in your `SecurityFilterChain` config —  that means only _HTTP paths_ are protected (`/admin/**`, `/user/**`, etc.)
- we want to **protect specific service methods**, not whole endpoints?
- Or you want different access rules on different _operations_ (like read-only for USER, full control for ADMIN)?
- Or you later call a service from another service (like microservices or internal layers), where no controller path exists?
→ Path-based rules won’t help you there.  
We need **method-level authorization**.

steps 1 - Enable Method Security
```
@Configuration
@EnableMethodSecurity
public class SecurityConfig {
    // your securityFilterChain bean here
}
```

step 2 - use Annotation
Common annotations:
- `@PreAuthorize` → check _before_ method runs
- `@PostAuthorize` → check _after_ method runs (used rarely)
- `@Secured` → simpler legacy alternative

```
@Service
public class UserService {

    @PreAuthorize("hasRole('ADMIN')")
    public void deleteUser(Long id) {
        // only ADMIN can delete
    }

    @PreAuthorize("hasAnyRole('ADMIN','USER')")
    public List<UserDto> getAllUsers() {
        // both ADMIN and USER can call
    }
}
```

we can we access runtime data
```
@PreAuthorize("#username == authentication.name or hasRole('ADMIN')")
public UserDto getUserProfile(String username) { ... }
```
--> Allows users to view _their own_ profile, or admins to view anyone’s.

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
