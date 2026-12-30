---
share: true
---

A custom Jakarta Bean Validation constraint is an annotation. Here is a field-level example using the Jakarta validation API. Put public types in separate files with the appropriate imports.

```java
@Target({ElementType.FIELD, ElementType.PARAMETER})
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = SlotCodeValidator.class)
public @interface SlotCode {
    String message() default "Expected two letters and four digits";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

public class SlotCodeValidator implements ConstraintValidator<SlotCode, String> {
    public boolean isValid(String value, ConstraintValidatorContext context) {
        return value == null || value.matches("[A-Z]{2}[0-9]{4}");
    }
}
```

Use @NotNull separately when mandatory. With @Valid on the request body, test AB1234, ab1234, missing value and an overlong value. Match annotation targets to the intended placement.

![[Pasted image 20250928151139.png|Pasted image 20250928151139.png]]

while implementing constraintValidator first is the validation class and second one is the type of field you are going to accept  when using annotation 

then override isValid method 
![[Pasted image 20250928150922.png|Pasted image 20250928150922.png]]

then use validation class name as annotation
![[Pasted image 20250928151922.png|Pasted image 20250928151922.png]]

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
