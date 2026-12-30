---
share: true
---

> [!note] Added · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Prerequisite order
1. [[02 DBMS/01 DBMS/01 DBMS foundations/01 LEC-1 INTRO|LEC-1 INTRO]] → [[02 DBMS/01 DBMS/01 DBMS foundations/02 LEC-2 DBMS Architecture|LEC-2 DBMS Architecture]] → [[02 DBMS/01 DBMS/01 DBMS foundations/03 LEC-3 Entity-Relationship Model|LEC-3 Entity-Relationship Model]] → [[02 DBMS/01 DBMS/01 DBMS foundations/04 LEC-4 Extended ER Features|LEC-4 Extended ER Features]] → [[02 DBMS/01 DBMS/01 DBMS foundations/05 LEC-5 ER Diagram Steps|LEC-5 ER Diagram Steps]] → [[02 DBMS/01 DBMS/01 DBMS foundations/07 LEC-7 Relational Model|LEC-7 Relational Model]] → [[02 DBMS/01 DBMS/01 DBMS foundations/08 LEC-8 Transformation of ER to Relational Model|LEC-8 Transformation of ER to Relational Model]]. Model customer, order and order line. Give order line a composite key (order_id, line_no). An order may contain the same product twice.
2. [[02 DBMS/01 DBMS/02 SQL/1. SQL Basics|1. SQL Basics]] → [[02 DBMS/01 DBMS/02 SQL/2. SQL Operators|2. SQL Operators]] → [[02 DBMS/01 DBMS/02 SQL/3. SQL Advanced Queries and Clauses|3. SQL Advanced Queries and Clauses]] → [[02 DBMS/01 DBMS/02 SQL/4. Questions|4. Questions]]. Use the separate SQL sequence between lectures 8 and 11. No assumption about the numbering gap.
3. [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/11 LEC-11 Normalisation|LEC-11 Normalisation]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/12 LEC-12 Transaction|LEC-12 Transaction]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/13 LEC-13 How to implement Atomicity and Durability in Transactions|LEC-13 How to implement Atomicity and Durability in Transactions]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/14 LEC-14 Indexing in DBMS|LEC-14 Indexing in DBMS]]. Work the examples below before book revision.
4. [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/15 LEC-15 NoSQL|LEC-15 NoSQL]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/16 LEC-16 Types of Databases|LEC-16 Types of Databases]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/17 LEC-17 Clustering in DBMS|LEC-17 Clustering in DBMS]] → lecture 18 on partitioning → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/19 Lec-19 Database Scaling Patterns|Lec-19 Database Scaling Patterns]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/20 LEC-20 CAP Theorem|LEC-20 CAP Theorem]] → [[02 DBMS/01 DBMS/03 Normalisation transactions and scaling/21 LEC-21 The Master-Slave Database Concept|LEC-21 The Master-Slave Database Concept]]. Revisit [[02 DBMS Complete.pdf|02 DBMS Complete.pdf]] and [[03 DBMS_Full_Notes.pdf|03 DBMS_Full_Notes.pdf]] for recall.

## SQL lab · run in a disposable SQLite database
Predict the result before executing. Every customer must appear, including one with only a cancelled order and one with no orders.

```sql
CREATE TABLE customer(id INTEGER PRIMARY KEY);
CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customer(id), state TEXT NOT NULL, amount INTEGER NOT NULL);
INSERT INTO customer VALUES (1),(2),(3);
INSERT INTO orders VALUES (10,1,'paid',40),(11,1,'paid',40),(12,2,'cancelled',80);
SELECT c.id, COUNT(o.id) AS purchases, COALESCE(SUM(o.amount),0) AS total
FROM customer c LEFT JOIN orders o
  ON o.customer_id=c.id AND o.state='paid'
GROUP BY c.id ORDER BY c.id;
```

Expected rows (1,2,80), (2,0,0), (3,0,0). Moving the paid filter to WHERE removes both zero rows. COUNT(*) counts the outer placeholder. SUM(DISTINCT amount) loses a real purchase. Pre-aggregate line items before joining to order totals. HAVING filters groups after aggregation.

```sql
CREATE INDEX orders_lookup ON orders(customer_id,state,id);
EXPLAIN QUERY PLAN SELECT id FROM orders
WHERE customer_id=1 AND state='paid' AND id>10 ORDER BY id LIMIT 10;
SELECT id, RANK() OVER (ORDER BY amount DESC) AS price_rank,
       ROW_NUMBER() OVER (ORDER BY amount DESC,id) AS position
FROM orders ORDER BY position;
```

Expect id 11 from the lookup. The equality prefix narrows a range ordered by id. Compare plans without the index on a larger dataset. A small scan can be cheaper. Every extra index consumes storage and adds writes. Ranks 1,2,2 contrast with positions 1,2,3. For pagination with ties use a unique tie-breaker in both cursor and ordering.

## Derive the schema
For R(student,course,instructor,office), assume course → instructor and instructor → office. Closing {student,course} yields all attributes. Neither alone works and neither can be derived. Split into Enrollment(student,course), Teaching(course,instructor), Instructor(instructor,office). Split office first on instructor, then teaching on course. Each shared determinant identifies one side, so each split is lossless. Both dependencies can be checked locally.

## Concurrent seat sale
Start with one seat. Two transactions read 1 then both save 0 and issue tickets. Use a conditional update `UPDATE slot SET remaining=remaining-1 WHERE id=? AND remaining>0` and require exactly one updated row before inserting the reservation in the same transaction. Enforce a unique request ID. Roll back the decrement if insertion fails. A retry must return the previous outcome. Test two independent connections starting together. Expect one booking and zero remaining. Handle serialization failures by bounded retry of the whole transaction.

A dirty read sees an uncommitted change. A nonrepeatable read sees a changed row. A phantom changes the predicate result. Two doctors each observing two on call and independently leaving illustrates write skew under snapshot isolation. Serialize the invariant with a shared lock or serializable transaction and retry as needed. Isolation names differ across engines. A write-ahead log must reach durable storage before its corresponding dirty data page. Recovery can redo committed work and undo incomplete changes depending on the algorithm. A checkpoint limits recovery work. Test restoring backups separately.

