---
share: true
---

On adding Spring Security dependency it's **default behavior**:
- It automatically protects **all endpoints**
- It creates a default user:
    - **Username:** `user`
    - **Password:** that random one from the console

we can customize username and password by adding these in application property 
spring.security.user.name=admin
spring.security.user.password=admin123

### Custom Security Configuration

We can explicitly configure:
- Which endpoints anyone can access (public)
- Which require login (protected)
- How login happens (Basic, Form, JWT, etc.)
- Whether CSRF is enabled

in a config class 
```
package com.example.demo.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.config.Customizer;

@Configuration
public class SecurityConfig {

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {

        http
            // Keep default CSRF protection for browser credentials.
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/public/**").permitAll() // anyone can access
                .anyRequest().authenticated() // everything else requires login
            )
            .httpBasic(Customizer.withDefaults());  // use Basic Auth

        return http.build();
    }
}

```

| Line                                         | Explanation                                                          |
| -------------------------------------------- | -------------------------------------------------------------------- |
| `@Configuration`                             | Marks class as config bean                                           |
| `securityFilterChain()`                      | Replaces the deprecated WebSecurityConfigurerAdapter                 |
| `csrf().disable()`                           | Disables CSRF protection. Review browser credentials first. |
| `.authorizeHttpRequests()`                   | Defines which routes are secured                                     |
| `.requestMatchers("/public/**").permitAll()` | Allow any request starting with `/public/`                           |
| `.anyRequest().authenticated()`              | All other routes need authentication                                 |
| `.httpBasic()`                               | Enables basic authentication (username/password in header)           |

**When does CSRF matter?**

Keep protection for browser-automatic credentials, including cookies and cached Basic credentials. JSON and stateless servers alone do not eliminate the risk. Disabling protection would require a separate API without ambient credentials. Use TLS.

### Custom User Authentication (Using UserDetailsService)

Right how can only add 1 user as admin but we want 
- Create multiple users (not just one)
- Assign roles (`USER`, `ADMIN`)
- Store their passwords safely
- Plug in a real authentication provider (in-memory or DB)

That’s exactly what `UserDetailsService` does.

It’s a Spring interface . Spring calls this **automatically** when someone tries to log in — it expects you to:
- Find that user (from memory or DB)
- Return a `UserDetails` object (which includes username, password, and roles).

```
package com.example.demo.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.provisioning.InMemoryUserDetailsManager;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

@Configuration
public class CustomUserDetailsConfig {

    @Bean
    public UserDetailsService userDetailsService(PasswordEncoder encoder) {
        UserDetails user = User.builder()
                .username("john")
                .password(encoder.encode("john123"))
                .roles("USER")
                .build();

        UserDetails admin = User.builder()
                .username("admin")
                .password(encoder.encode("admin123"))
                .roles("ADMIN") // 
                .build();
                
    // `roles("ADMIN")` → Adds `ROLE_ADMIN` automatically (Spring prefixes roles with `ROLE_` internally).

        return new InMemoryUserDetailsManager(user, admin); 
        // A ready-made implementation that stores users in memory.  
we can replace it with a DB-backed one. 
    }

    @Bean
    public PasswordEncoder passwordEncoder() { 
        return new BCryptPasswordEncoder();
        // Hashes passwords using **BCrypt** (a secure algorithm).
    }
}

```

now both user and admin can access this

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
