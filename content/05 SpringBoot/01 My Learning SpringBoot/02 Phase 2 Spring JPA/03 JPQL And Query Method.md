---
share: true
---

Assume you have an entity `Patient` like this:

```
@Entity
public class Patient {     
@Id    
@GeneratedValue(strategy = GenerationType.IDENTITY)     
private Long id;      
private String name;     
private String bloodGroup;     
private int age;     
private String status;
// getters & setters 
}
```
And you’re working inside a `PatientRepository extends JpaRepository<Patient, Long>`.

**1. Query Methods in JPA 

- How method names (e.g., `findByName`, `countByStatus`) get translated into queries.
- Keywords: `And`, `Or`, `Between`, `Like`, `In`, `OrderBy`.
- When to rely on these instead of writing custom queries.

```
// find patients by name
List<Patient> findByName(String name);

// find patients older than given age
List<Patient> findByAgeGreaterThan(int age);

// count patients with given blood group
long countByBloodGroup(String bloodGroup);

// find patients by blood group, ordered by age
List<Patient> findByBloodGroupOrderByAgeDesc(String bloodGroup);

```

---

**2. @Query for Custom JPQL 

- Writing custom JPQL queries directly inside repository methods.
- Difference between **JPQL** (works with entity objects/fields) vs SQL (works with DB tables/columns).
- Example:

```
@Query("SELECT p FROM Patient p WHERE p.bloodGroup = :bloodGroup")
List<Patient> findByBloodGroupJPQL(@Param("bloodGroup") String bloodGroup);

@Query("SELECT p FROM Patient p WHERE p.age BETWEEN :min AND :max")
List<Patient> findByAgeRange(@Param("min") int min, @Param("max") int max);

```

---

**3. Group By Queries in JPQL 
- Using `GROUP BY` and `HAVING` with JPQL.
- Example: count patients by blood group:
- 👉 Returns a `List<Object[]>`, where `obj[0] = bloodGroup`, `obj[1] = count`.

```
@Query("SELECT p.bloodGroup, COUNT(p) FROM Patient p GROUP BY p.bloodGroup")
List<Object[]> countPatientsByBloodGroup();

```



---

**4. Native SQL Queries in JPARepository

- Running raw SQL queries directly on the DB.
- Useful when JPQL can’t express something.
- Example:
```
@Query(value = "SELECT * FROM patient WHERE age > ?1", nativeQuery = true)
List<Patient> findPatientsOlderThan(int age);

```
---

**5. Modifying Queries (@Modifying)

- Writing update/delete queries.
- For a declared update query use @Modifying within a transaction, often supplied by the calling service. Bulk updates bypass managed entity state. Flush pending changes as needed and clear or refresh stale entities.
- Example:
```
@Modifying
@Transactional
@Query("UPDATE Patient p SET p.status = :status WHERE p.id = :id")
int updatePatientStatus(@Param("id") Long id, @Param("status") String status);

@Modifying
@Transactional
@Query("DELETE FROM Patient p WHERE p.age < :age")
int deletePatientsYoungerThan(@Param("age") int age);

```
---

**6. Projections 

- **Interface-based projections**: map query results to an interface.
-  Example (interface-based):

```
public interface PatientSummary {
    String getName();
    String getBloodGroup();
}

@Query("SELECT p.name AS name, p.bloodGroup AS bloodGroup FROM Patient p")
List<PatientSummary> findPatientSummaries();

```

- **Class-based projections**: use DTOs with constructors.
- Example (Class-based):

```
public class PatientDTO {
    private String name;
    private String bloodGroup;

    public PatientDTO(String name, String bloodGroup) {
        this.name = name;
        this.bloodGroup = bloodGroup;
    }

    // getters
}

@Query("SELECT new com.example.demo.PatientDTO(p.name, p.bloodGroup) FROM Patient p")
List<PatientDTO> findPatientDTOs();

```

---

**7. Pagination with Pageable

- Use `Pageable` and `Page<T>` to paginate results.
- Example:
```
Page<Patient> findByBloodGroup(String bloodGroup, Pageable pageable);

// usage in service
Pageable pageable = PageRequest.of(0, 5, Sort.by("age").descending().and(Sort.by("id")));
Page<Patient> page = patientRepository.findByBloodGroup("O+", pageable);

```
- Combine with `Sort` for ordered results.

> [!info] Corrected · Fresher review 2026
> [[Non-DSA review register|Non-DSA review register]]
