---
share: true
---

Entity
```
package User_Managment.Crud_API.entity;

@Entity
@Table(name = "users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String username;

    @Column(nullable = false)
    private String password;

    @Column(nullable = false)
    private String role; // e.g., ROLE_USER, ROLE_ADMIN

    @Email
    private String email;
    private int age;
}

```
 DTO — `UserDto.java`
```
package User_Managment.Crud_API.dto;

@Data
public class UserDto {
    @NotBlank(message = "Name cannot be empty")
    private String username;
    private String password;

    @Email
    private String email;
    private int age;
}

```
 Repository — `UserRepository.java`

```
package User_Managment.Crud_API.repository;

public interface UserRepository extends JpaRepository<User, Long> {
    Optional<User> findByUsername(String username);
}

```
 Wrapper — `CustomUserDetails.java`

```
package User_Managment.Crud_API.wrapper;

public class CustomUserDetails implements UserDetails {
    private final User user;

    public CustomUserDetails(User user) {
        this.user = user;
    }

    @Override
    public List<GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority(user.getRole()));
    }

    @Override
    public String getPassword() { return user.getPassword(); }

    @Override
    public String getUsername() { return user.getUsername(); }

    @Override public boolean isAccountNonExpired() { return true; }
    @Override public boolean isAccountNonLocked() { return true; }
    @Override public boolean isCredentialsNonExpired() { return true; }
    @Override public boolean isEnabled() { return true; }
}

```
 Custom Service — `CustomUserDetailService.java`

```
package User_Managment.Crud_API.service.implementation;

@Service
public class CustomUserDetailService implements UserDetailsService {

    private final UserRepository userRepository;

    public CustomUserDetailService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        var user = userRepository.findByUsername(username)
                .orElseThrow(() -> new UsernameNotFoundException("User not found: " + username));

        return new CustomUserDetails(user);
    }
}

```
 Security Config — `SecurityConfig.java`

```
package User_Managment.Crud_API.config;

@Configuration
@EnableMethodSecurity
public class SecurityConfig {

    private final CustomUserDetailService customUserDetailService;

    public SecurityConfig(CustomUserDetailService customUserDetailService) {
        this.customUserDetailService = customUserDetailService;
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    // Role hierarchy
    @Bean
    public RoleHierarchy roleHierarchy() {
        String hierarchy = "ROLE_ADMIN > ROLE_USER";
        return RoleHierarchyImpl.fromHierarchy(hierarchy);
    }

    @Bean
    public GrantedAuthoritiesMapper authoritiesMapper(RoleHierarchy roleHierarchy) {
        return new RoleHierarchyAuthoritiesMapper(roleHierarchy);
    }

    @Bean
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

    @Bean
    public AuthenticationManager authenticationManager(AuthenticationConfiguration config) throws Exception {
        return config.getAuthenticationManager();
    }
}

```
 Controller — `UserController.java`

```
package User_Managment.Crud_API.controller;

@RestController
@RequestMapping("/entry")
public class UserController {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    public UserController(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    // Public Register
    @PostMapping("/public/register")
    public String registerUser(@RequestBody UserDto dto) {
        if (userRepository.findByUsername(dto.getUsername()).isPresent()) {
            return "❌ Username already exists!";
        }

        User user = new User();
        user.setUsername(dto.getUsername());
        user.setPassword(passwordEncoder.encode(dto.getPassword()));
        user.setEmail(dto.getEmail());
        user.setAge(dto.getAge());
        user.setRole("ROLE_USER");

        userRepository.save(user);
        return "✅ User registered successfully!";
    }

    // Public
    @GetMapping("/public/hello")
    public String publicHello() {
        return "Hello from public endpoint 👋";
    }

    // USER
    @GetMapping("/user/hello")
    public String userHello() {
        return "Hello USER 👤 — you have limited access.";
    }

    // ADMIN
    @GetMapping("/admin/hello")
    public String adminHello() {
        return "Hello ADMIN 🔑 — you have full access.";
    }
}

```


Flow in Get and Post request 

post 
```
DispatcherServlet 
   ↓
UserController.createUser()
   ↓
UserService.createUser()
   ↓
UserRepository.save()  →  [INSERT INTO DB]
   ↑
Return saved user → UserService → Controller
   ↑
JSON Response to Postman

```

get
```
DispatcherServlet 
   ↓
Spring Security FilterChain (check token/auth)
   ↓
UserController.getUserById()
   ↓
UserService.getUserById()
   ↓
UserRepository.findById()  → [SELECT FROM DB]
   ↑
Return UserDto → Controller → JSON response

```

in Security Filter Chain we use .httpBasic(); 
- Spring’s `BasicAuthenticationFilter` sees this header.
- Extracts username & password.
- Calls your custom `UserDetailsService` to load the user.

public class CustomUserDetailsService implements UserDetailsService in this we load from Db 

```
   @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        User user = userRepository.findByUsername(username)
                   .orElseThrow(() -> new UsernameNotFoundException("User not found"));
        return new CustomUserDetails(user);
    }
```

here we return our `CustomUserDetails` (which wraps the DB user).
- The filter checks password:
    `passwordEncoder.matches(rawPassword, encodedPasswordFromDB)`
- If it matches → Authentication successful → SecurityContext is updated with user info.
- Request continues to controller.
- If not → `401 Unauthorized`.

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
