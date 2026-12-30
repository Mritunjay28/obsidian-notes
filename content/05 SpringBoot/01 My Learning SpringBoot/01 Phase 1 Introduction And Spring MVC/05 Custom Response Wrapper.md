---
share: true
---

An API may wrap response DTOs for consistency. Keep real HTTP status codes and omit a body on 204. Example JSON

`{   "status": "success",   "data": {...},   "message": "User fetched successfully" }`

-> first Create a generic response wrapper in wrapper package 
Make a class like this:

`package User_Managment.Crud_API.Response;  import lombok.AllArgsConstructor; import lombok.Data; import lombok.NoArgsConstructor;  @Data @NoArgsConstructor @AllArgsConstructor public class ApiResponse<T> {     private String status;     private String message;     private T data; }`

- `T` makes it generic (can hold User, List<User>, String, etc.)
    status`: `"success"` or `"error"`
    message`: any custom message
    data`: actual payload

In controller just change it (see code in write mode)

```
@GetMapping("/{id}")
public ResponseEntity<ApiResponse<User>> getUserById(@PathVariable Long id) {
    User user = userRepository.findById(id)
            .orElseThrow(() -> new ResourcesNotfoundException("User Not Found with id " + id));

    ApiResponse<User> response = new ApiResponse<>(
            "success",
            "User fetched successfully",
            user
    );

    return ResponseEntity.ok(response);
}
```
their is  one more better way is to have a error and data in api response and each time only one will return .

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
