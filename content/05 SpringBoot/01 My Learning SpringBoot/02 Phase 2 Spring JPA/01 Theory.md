---
share: true
---

![[Pasted image 20250929185715.png|Pasted image 20250929185715.png]]
⚡ **Analogy**:

- Hibernate = The car engine (powerful but complex).
- JPA = The driving standard (rules everyone follows).
- Spring Data JPA = Automatic gear system (you just press the pedal, no need to change gears manually).

**JPA (specification)**, **Hibernate (implementation)**, and **Spring Data JPA (abstraction)**.

#### The Internal Working of JPARepository

- Spring creates a **proxy implementation** of your repository interface at runtime.
- It uses **EntityManager** under the hood to execute queries.
- This is why you don’t see the implementation class — Spring wires it automatically.
Under the hood: Repository → EntityManager → Hibernate → Database.

#### **Entity Annotation in Spring Data JPA 

- `@Entity` → marks class as JPA entity.
- `@Table(name = "users")` → map entity to DB table.
- Primary keys with `@Id` and `@GeneratedValue`.

#### Get Query using JPARepository

- Built-in methods like `findAll()`, `findById()`, `save()`.
- Custom query methods → `findByName(String name)
- Queries auto-generated based on method name
- Use Camel case to write queries  like in example we must have name field in entity then only we use FindByName , if suppose age is their then FindByAge .

![[Pasted image 20250929192942.png]]

![[Pasted image 20250929190634.png]]
- States of an entity:

1. **Transient** (new object, not persisted).
2. **Persistent** (managed by EntityManager, synced with DB).
3. **Detached** (no longer managed).
4. **Removed** (marked for deletion).

- `EntityManager` handles these transitions.
- PersistenceContext = the **first-level cache** of Hibernate.
- Ensures identity (same object reference returned for the same DB row).
- Optimizes queries and updates.

![[Pasted image 20250929190931.png]]

![[Pasted image 20250929190839.png]]


### **Database Initialization or Data Seeding 

	- make `data.sql` or `schema.sql` in resources package and add sql query / dummy data sql query → Spring Boot auto-runs them at startup.
	- in application property added these here classpath mean file is in resources folder

![[Pasted image 20250929191813.png]]

- Insert initial data into DB.

#### Enumerated Types in Entity
- Store Java `enum` in DB.
- `@Enumerated(EnumType.STRING)` → saves as text (recommended).
- `@Enumerated(EnumType.ORDINAL)` → saves as integer (not safe if Enum order changes).


JPA QUERY METHOD
![[Pasted image 20250929193512.png]]
![[Pasted image 20250929193530.png]]
![[Pasted image 20250929193546.png]]

### **Dirty Checking with Transactional Annotation 

- Hibernate tracks changes in persistent entities inside a transaction.
- At commit, it automatically generates SQL `UPDATE` if something changed.
- No need to explicitly call `update()`.
- if all query are successfully executed in the method then it commit the changes , but if any error occur then i rollback whole changes done by method.
- Very IMP annotation
![[Pasted image 20251222141159.png]]
@Transaction Annotation helps as it follow ACID Conditions
ACID guarantees:

- **Atomicity**: both steps or none. Ensure that transaction commit only if all steps occur else role back change in that session
- **Consistency**: balances never violate rules . Ensure Data is Consistent in DB before and after transaction
- **Isolation**: no one sees half-transfer, If multiple transaction simultaneously do not interfere with each other 
- **Durability**: once done, it stays done. Ensure Committed transaction will never be lose despite system failure
#### Annotation:

- `@Table(name="users", uniqueConstraints = {...}, indexes = {...})`.
- Define **unique columns** or create **DB indexes** from entity itself.
- `@Column` properties :- `nullable`, `unique`, `length`, `precision`, `scale`.


## **As Dirty check is then When should you call `save()` then?**

### When repository save is useful

1. **Creating a new entity**
    `User u = new User("Rahul", 25); repo.save(u);  // SQL may wait until flush`
    
2. **Working with a detached entity** (not in persistence context).  (no longer associated with the current persistence context)
    Example: If you received an object from outside a transaction (like from Controller), Hibernate doesn’t track it.
    
    - Merge copies state into a managed instance. Use the returned instance or load the target and apply allowed changes.
    `@Transactional `
    `public void update(User incomingUser) {    `
    ` User managed = repo.save(incomingUser); }`
    
3. **Bulk updates/inserts outside managed scope** → because dirty checking only works on managed entities.

```
@Service
public class UserService {

    @Autowired
    private UserRepository repo;

    // Step 1: Load inside a transaction (Managed)
    @Transactional
    public User loadUser(Long id) {
        User user = repo.findById(id).get(); // managed here
        System.out.println("Loaded user: " + user.getName());
        return user; // returning outside transaction
    }

    // Step 2: Try to modify outside transaction (Detached)
    public void updateUser(User user) {
        user.setName("Updated Name"); // no transaction -> detached
        // Hibernate won’t know about this change!
        // You must call repo.save(user) to merge it back
    }
}

```

Let’s break this down carefully:
```java
@Transactional
public void update(User incomingUser) {     repo.save(incomingUser); }
```
### 1. What’s going on here?

- `incomingUser` is coming **from outside the persistence context** (maybe from the controller → JSON request body → deserialized into a `User` object).
- This object is **not managed by Hibernate**.  
    👉 It’s in the **detached / transient** state.
- Spring Data chooses persist for entities detected as new and merge otherwise. A non-null assigned ID alone does not establish that a row exists. Never merge an untrusted request wholesale.

### 2. Alternative approach (preferred)
Instead of blindly calling `save(incomingUser)`, you usually do this:

```
@Transactional
public void update(User incomingUser) {
    User managedUser = repo.findById(incomingUser.getId())
                           .orElseThrow(...);

    // copy only fields you want to update (prevents overwriting everything)
    managedUser.setName(incomingUser.getName());
    managedUser.setEmail(incomingUser.getEmail());

    // no need to call save(managedUser)!
    // Hibernate will dirty-check and flush update automatically
}

```
Here:

- `managedUser` is attached to the persistence context.
- When you change it, dirty checking will detect modifications and auto-`UPDATE` at commit.
- This avoids overwriting unintended fields (like password, roles, etc.) that may be `null` in `incomingUser`.
### 3. Key takeaway

- **Detached** — merge and use the result, or load and patch a managed instance.
- **Case B: Loading entity inside transaction, modifying it → no `save()` needed (dirty check works).**

***Managed by Hibernate***
- A new entity may become managed via persist, repository save or cascading persist.
- **Once managed in same transaction → no save needed for changes.**
- Detachment depends on the persistence context lifetime. These examples assume a transaction-scoped context that closes on completion.
![[Pasted image 20251222132850.png|Pasted image 20251222132850.png]]

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
