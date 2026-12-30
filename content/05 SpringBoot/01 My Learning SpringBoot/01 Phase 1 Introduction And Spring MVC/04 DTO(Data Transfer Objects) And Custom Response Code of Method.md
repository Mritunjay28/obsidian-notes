---
share: true
---

Right now, our API directly exposes the `User` **entity**. That’s not ideal because:

1. Entity might contain sensitive/internal fields (e.g., password, internal IDs).
2. Entities are tied to database schema → changing DB means breaking API.
3. Good practice: Keep **separation** between DB objects and API objects.

 Example:- 
 Suppose in future you add a `password` field to `User` entity.
- If you expose entity → password leaks in response ❌.
- If you use DTO → only send name, email, age ✅.


-> make DTO and ModelMapper PACKAGES AND have classes for the same to Covert Entity to DTO and from DTO to Entity


```
public ResponseEntity<UserDto> createUser(@Valid @RequestBody UserDto userDto){  
        return ResponseEntity.status(HttpStatus.CREATED).body(userService.createUser(userDto));  
}

```

when want to sent status code according to operation