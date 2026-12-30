---
share: true
---

No need to send

```
GET /users/5
```

Instead

```
GET /users/me
```

# Step 1

JWT Filter already does

```
SecurityContextHolder.getContext().setAuthentication(authenticationToken);
```

After this line, Spring already knows who the user is.

# Step 2

Create a helper method

```
@Service
@RequiredArgsConstructor
public class UserService {    
private final UserRepository userRepository;    

public User getLoggedInUser() {        
String email = SecurityContextHolder.getContext().getAuthentication().getName();       
 return userRepository.findByEmail(email)
		 .orElseThrow(() -> new RuntimeException("User not found"));
}
}
```
# Step 3

Use it

```
@RestController
@RequiredArgsConstructor
public class UserController {    
private final UserService userService;    

@GetMapping("/profile")    
public User profile() {
return userService.getLoggedInUser();    
}

}
```

Now

```
GET /profile
```

returns only the logged-in user's data.