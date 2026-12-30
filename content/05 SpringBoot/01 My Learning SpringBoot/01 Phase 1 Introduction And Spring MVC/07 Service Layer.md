---
share: true
---


Right now, our `Controller` directly calls the `Repository`. That works for small projects, but in real-world apps it becomes messy:
- Business logic is mixed into controllers.
- Harder to test.
- Harder to reuse code.
- A separate application service can isolate business rules. MVC itself does not require a service interface.

-> Now we create a package named Service in which we will have service interface and implementation of entity , first we will create interface then we will  write implementation by implementing service interface 
-> now we will remove userrepository variable in restcontroller and add userservice variable
-> in userservice we will have userrepository variable and implement all service method 
-> The screenshot demonstrates reflection. Prefer explicit mapping of allowed PATCH fields to prevent mass assignment. ![[Pasted image 20250928144441.png|Pasted image 20250928144441.png]]
in controller
![[Pasted image 20250928152306.png|Pasted image 20250928152306.png]]

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
