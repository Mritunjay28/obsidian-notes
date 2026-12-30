---
share: true
---


-> Bidirectional Mapping : - Suppose we have two entities: `Student` and `Course`.
- From a **student’s perspective**, we want:
    `student.getCourses();`
- From a **course’s perspective**, we also want:
    `course.getStudents();`

if we add both 
```
class Student {
   @ManyToMany
   List<Course> courses;
}

class Course {
   @ManyToMany
   List<Student> students;
}
```
Now, Hibernate sees two mappings → it thinks there are two separate relationships and creates two join tables 🤯.

to solve this we have 
-> **Owning Side** (responsible for writing to the database), and the other side as the **Inverse side** (just for reading/mirroring).
- **Owning side** → the side that actually controls the foreign key column in the database.
    - This side’s mapping decides what goes into the DB.
    - Example: in `@ManyToOne`, the “many” side is the owner because it physically has the foreign key.
- **Inverse side (mappedBy)** → the side that just mirrors the relationship.
    - You mark it with `mappedBy = "fieldName"`.
    - This side doesn’t generate extra updates. It just reflects what the owner says.

Types:-
# 🏗 1. **One-to-One**

**Real-world examples:**
- User ↔ Profile
- Order ↔ Payment
- Country ↔ Capital
### 💡 First Principles
- In DB, 1–1 can be modeled in **two ways**:
    1. Add FK in either table (`user.profile_id` OR `profile.user_id`).
    2. Or merge both into a single table (but then not really two entities).
- Question: **Which entity depends on which?**
### 🔥 Design Rules
- The **dependent entity (child)** should own the FK → it can’t exist without the parent.
- The **parent entity (root)** should not carry FKs for optional dependents → wasteful `NULL`s.
#### ✅ Example 1: User ↔ Profile
- A user may exist without a profile → profile depends on user.
- FK → `profile.user_id`
- **Profile = owning side**
```
@Entity
class User {
    @Id Long id;

    @OneToOne(mappedBy = "user")
    Profile profile;
}

@Entity
class Profile {
    @Id Long id;

    @OneToOne
    @JoinColumn(name = "user_id") // FK here
    User user;
}

```
 ✅ Example 2: Order ↔ Payment
- Payment cannot exist without an Order.
- FK → `payment.order_id`
- **Payment = owning side**

But if business rules say _every order MUST have exactly one payment record_, you could push FK into `order.payment_id`. But that’s less common.
👉 **Rule of Thumb:** In One-to-One, **child/dependent entity = owning side.**
# 🏗 2. **One-to-Many / Many-to-One**

**Real-world examples:**
- User ↔ Posts
- Department ↔ Employees
- Category ↔ Products
### 💡 First Principles
- For a conventional bidirectional one-to-many FK mapping the key sits on the **many** side (you don’t want an array of IDs inside User table).
### 🔥 Design Rules
- The **“many” entity owns the relationship**, because its table carries the FK.
### ✅ Example: User ↔ Posts

`post table → user_id (FK)`

```
@Entity
class User {
    @Id Long id;

    @OneToMany(mappedBy = "user")
    List<Post> posts;
}

@Entity
class Post {
    @Id Long id;

    @ManyToOne
    @JoinColumn(name = "user_id") // FK
    User user;
}

```
- `Post` = owning side
- `User` = inverse
👉 Always: **Many side owns.**

# 🏗 3. **Many-to-Many**

**Real-world examples:**
- Student ↔ Course
- Actor ↔ Movie
- Developer ↔ Project
### 💡 First Principles
- In DB, we must use a **join table** (`student_course`).
- Both sides are “many”, so who should own?
- Technically either can, but in practice: choose the side you query more often.
### 🔥 Design Rules
- Put `@JoinTable` in whichever entity is **business primary** (the one you’ll save/update more often).
- The other side just mirrors with `mappedBy`.
### ✅ Example: Student ↔ Course

```
@Entity
class Student {
    @Id Long id;

    @ManyToMany
    @JoinTable(
       name = "student_course",
       joinColumns = @JoinColumn(name = "student_id"),
       inverseJoinColumns = @JoinColumn(name = "course_id")
    )
    List<Course> courses;
}

@Entity
class Course {
    @Id Long id;

    @ManyToMany(mappedBy = "courses")
    List<Student> students;
}

```

- `Student` = owning side (chooses join table structure).
- `Course` = inverse side.
# 🏗 4. **Owning Side vs Inverse Side (Big Picture)**

|Mapping|Who’s Owning Side?|
|---|---|
|One-to-One|Dependent/child entity (FK in its table)|
|One-to-Many|“Many” entity (FK in its table)|
|Many-to-One|Same as above (the “many” class)|
|Many-to-Many|The one with `@JoinTable` (business-driven choice)|
***Consistency***:
    - Always set both sides in code (`user.setProfile(p)` AND `p.setUser(user)`) to avoid weird states.
# Cascading in JPA

**Problem without cascade:**  
If you want to save a patient and its insurance, you’d need:
`repo.save(insurance); `
`repo.save(patient);`

That’s repetitive. Cascade says: _“when I save/delete/merge the parent, do the same for children automatically.”_

**Cascade types:**

- `PERSIST` → save children when saving parent.
- `MERGE` → update children when updating parent.
- `REMOVE` → delete children when deleting parent.
- `REFRESH` → refresh children when refreshing parent.
- `DETACH` → detach children from persistence context.
- `ALL` → all of the above.

**Example:**

**`@OneToOne(mappedBy = "patient", cascade = CascadeType.ALL) `
`private Insurance insurance;`**

**Now just:**

**`Insurance insurance = new Insurance(); insurance.setPatient(patient); patient.setInsurance(insurance); `
`repo.save(patient); // insurance auto-saved`**

# Re-assign Appointment (Cascading Example)

**Problem:**  
What if appointment was linked to `patient A`, now must move to `patient B`?
If you don’t update both sides correctly:

- Old patient still thinks appointment exists.
- DB may not update FK.
- Orphan removal may delete appointment unintentionally.

**Solution:**  Always maintain both sides.

`oldPatient.getAppointments().remove(appt);`
`newPatient.getAppointments().add(appt);` for a reassignable child. Do not rely on moving an orphan-removal child after removal.
` appt.setPatient(newPatient);`
Then save.

# OrphanRemoval vs Cascade REMOVE

**Problem:**  
Suppose you want deleting a parent to also delete children. Easy → `CascadeType.REMOVE`.
But what if you just remove a child from the parent’s collection? By default, it only _unlinks_ but doesn’t delete DB row.

👉 That’s what **`orphanRemoval = true`** is for.
- `CascadeType.REMOVE`: delete children when parent is deleted.
- `orphanRemoval = true`: delete child if it’s removed from the collection.

**Example:**

`@OneToMany(mappedBy = "patient", cascade = CascadeType.ALL, orphanRemoval = true) private List<Appointment> appointments;`
`patient.getAppointments().remove(appt);  // appt deleted in DB automatically`

# FetchType EAGER vs LAZY

### 1. **EAGER**

The association must be available when returned. Separate selects are possible, so check for N+1 even here.

- Children are loaded **immediately** with parent.
- Hibernate may join or issue secondary queries.
- Good when you _always need_ related data.
- Default for: `@OneToOne`, `@ManyToOne`.

**Example:**

`@OneToOne(fetch = FetchType.EAGER) private Insurance insurance;`

SQL behind the scenes:

`SELECT p.*, i.* FROM patient p LEFT JOIN insurance i ON p.id = i.patient_id;`

👉 Advantage: fewer queries if you always need children.  
👉 Disadvantage: heavy joins even if you don’t need them → performance hit, Cartesian explosion if many children.
### 2. **LAZY**

- LAZY requests deferred fetching. JPA treats it as a hint.
- A collection wrapper may initialize on iteration or size access, requiring an open persistence context.
- Default for: `@OneToMany`, `@ManyToMany`.

**Example:**

`@OneToMany(mappedBy = "patient", fetch = FetchType.LAZY) private List<Appointment> appointments;`

SQL behind the scenes:

`SELECT * FROM patient; -- first -- and only when you call p.getAppointments(): SELECT * FROM appointment WHERE patient_id = ?;`

👉 Advantage: faster initial queries, no unnecessary data.  
👉 Disadvantage: can lead to **N+1 problem** if you loop over multiple parents.

## Best Practices

- Default everything to **LAZY**.
- If you need related entities → fetch them explicitly with:
    - **JPQL JOIN FETCH**
    - **EntityGraph**
    - **DTO projections**
- This gives you **control** instead of Hibernate deciding for you.


# N+1 Query Problem

if default/ set fetch type is lazy then if you call an entity and you also want some related data the it will call each query for each access .
In JPA:

`List<Patient> patients = patientRepo.findAll();`
` for(Patient p : patients) {    System.out.println(p.getAppointments().size()); }`

- Query 1: `SELECT * FROM patient` → fetch all patients (say 100).
- Then, for each patient:  
    Query 2: `SELECT * FROM appointment WHERE patient_id = 1`  
    Query 3: `SELECT * FROM appointment WHERE patient_id = 2`  
    ... up to Query 101.

👉 That’s **1 + N queries** = **N+1 problem**.

## Why does this happen?

- Because **default fetch type for OneToMany is LAZY**.
- JPA fetches patients first (cheap).
- Then, when you access `patient.getAppointments()`, Hibernate realizes:  
    _“Oops, I don’t have appointments in memory, let me fire a query for this patient.”_

This repeats for every patient.

## Why is it bad?

- **Performance disaster**:
    - If N = 1000 patients → 1001 queries.
    - If each query takes ~5ms → 5 seconds wasted.
- **Database overload**: multiple round-trips, locks, caching overhead.
- **Scaling bottleneck**: with bigger data, the issue explodes.

## Solutions

### ✅ 1. **Fetch Join**

Force Hibernate to join in a single query:
`@Query("SELECT p FROM Patient p LEFT JOIN FETCH p.appointments")`
` List<Patient> findAllWithAppointments();`

Now → **1 query only**.
### ✅ 2. **Entity Graphs**

Tell JPA which relationships to fetch:
`@EntityGraph(attributePaths = "appointments") List<Patient> findAll();`
Same result as fetch join, but cleaner with Spring Data JPA.
### ✅ 3. **Batch Fetching**

Hibernate feature: fetch children in batches.
`@OneToMany(mappedBy = "patient") @BatchSize(size = 20) `
`private List<Appointment> appointments;`

Instead of N queries, Hibernate groups them:

- Query 1: Patients
- Query 2: Appointments for patient 1–20
- Query 3: Appointments for patient 21–40  
    👉 Reduces round-trips.

### ✅ 4. **DTO Projection**

Skip fetching entities, directly fetch what you need:

`@Query("SELECT new com.example.dto.PatientDTO(p.id, p.name, a.date) " +        "FROM Patient p LEFT JOIN p.appointments a") List<PatientDTO> 

`findPatientWithAppointments();`

Loads exactly the fields → **no lazy loading risk**.


// so basically if we have 2 tables 

student - id,name, dept_id
depatment - id,name 

deptid=id of deptartment ![[Pasted image 20261224174541.png]]

foreign key : if in a table we have a column which primary key of another table then this column is foreign key.

and entity with foreign key is the owning which contain @joincolumn . and in other table (department we have specify that to which we are mapping it )

eg : 
## 1. One-to-One
**Student.java**
```
@OneToOne
@JoinColumn(name = "card_id", unique = true)
private IdCard card;
```

**IdCard.java**
```
@OneToOne(mappedBy = "card")
// we mappedBy as "card" because in student.java we have (private IdCard card;)

private Student student;
```
- Foreign key: `card_id` in Student.
- Owning side: Student.

## 2. One-to-Many and Many-to-One
These are opposite sides of the same relationship.
**Department.java**
```
@OneToMany(mappedBy = "department")
private List<Student> students = new ArrayList<>();
```

**Student.java**
```
@ManyToOne
@JoinColumn(name = "department_id")
private Department department;
```
- Foreign key: `department_id` in Student.
- Owning side: Student (many side).

## 3. Many-to-Many
**Student.java**
```
@ManyToMany
@JoinTable( // useful for conjuction 
    name = "student_course",  // Name of the third table.
    
    joinColumns = @JoinColumn(name = "student_id"), 
    // Foreign key referencing the **current entity** (Student).
    
    inverseJoinColumns = @JoinColumn(name = "course_id")
    // Foreign key referencing the **other entity** (Course).
)
private Set<Course> courses = new HashSet<>();
```

**Course.java**
```
@ManyToMany(mappedBy = "courses") // mappedby=courses (private Set<Course> courses)
private Set<Student> students= new ArrayList<>();
```

- Foreign keys: `student_id` and `course_id` in the third table.
- Owning side: Student.


**Simple trick to remember**
 - `joinColumns` → My ID.
- `inverseJoinColumns` → Other entity's ID.
- `mappedBy` → Other entity's owning field name.
- `@JoinTable` → Third table connecting both entities.

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Changes and practice checks]]
