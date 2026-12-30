---
share: true
---

-> As we have add Validation we might get some error like if user is not found or wrong request body
-> And when we do Api call in Postman we just get bad request error and an unhandled exception can fail this request while the server continues running
-> to handle this we make a package exception in this me make a GlobalExceptionHandler class where we will write all exception classes method here 
-> we have to create class for exception  but some exception already have class like Method Validation error but like some error id_not_found error we have to create 

- A **domain error** may extend `RuntimeException` when the caller is not required to handle it.  
    Example:
    - `ResourceNotFoundException`
    - `InvalidOrderStateException`
    - `UserAlreadyExistsException`

- Use a **checked exception** when callers should explicitly handle or propagate a recoverable condition. Infrastructure failures can also be unchecked.  
    Example:
    
    - `FileProcessingException` (if wrapping `IOException`)
    - `DatabaseConnectionException`


example :

```
public class UserAlreadyExistsException extends RuntimeException {
    public UserAlreadyExistsException(String message) {
        super(message);
    }

and in global excepetion class

 @ExceptionHandler(SomeCustomException.class)
public ResponseEntity<Map<String, String>> handleSomeCustomException(SomeCustomException ex) {

    Map<String, String> error = new HashMap<>();
    
    error.put("error", ex.getMessage()); // message you passed in "throw new SomeCustomException(...)"
    
    return new ResponseEntity<>(error, HttpStatus.SOME_STATUS);
}
```

-> if want to send multiple errors together then 

```
@ExceptionHandler(MethodArgumentNotValidException.class)
public ResponseEntity<Map<String, String>> handleValidationErrors(MethodArgumentNotValidException ex) {

    Map<String, String> errors = new HashMap<>();
    
    ex.getBindingResult().getFieldErrors().forEach(error -> {
        errors.put(error.getField(), error.getDefaultMessage());
    });
    
    return new ResponseEntity<>(errors, HttpStatus.BAD_REQUEST);
}
```

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
