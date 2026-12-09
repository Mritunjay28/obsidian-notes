---
share: true
---

# Core Java — Additional Interview and OA Notes

> Java 17/21 baseline. Examples are independent, with standard imports assumed (`java.util.*`, `java.util.stream.*`, `java.util.function.*`, `java.io.*`, `java.nio.file.*`). Statements are normally placed in a method. ERROR lines are intentional teaching examples.

## 3.1 Collections Framework

### Hierarchy

```text
Iterable
└── Collection
    ├── List       → ArrayList, LinkedList, Vector
    ├── Set        → HashSet, LinkedHashSet, SortedSet → NavigableSet → TreeSet
    └── Queue      → PriorityQueue
        └── Deque  → ArrayDeque, LinkedList
Map (separate hierarchy)
├── HashMap → LinkedHashMap
├── SortedMap → NavigableMap → TreeMap
├── Hashtable
└── ConcurrentMap → ConcurrentHashMap
```

This is a selected hierarchy; Java 21 additionally provides SequencedCollection, SequencedSet and SequencedMap for well-defined encounter order. Map is not a Collection; `keySet()`, `values()` and `entrySet()` expose collection views.

### Comparison table

Complexities refer to typical operations, not arbitrary ones; hash operations are expected average-case with well-distributed hashes. Ordered tree operations are O(log n). All ordinary implementations below are not thread-safe unless explicitly stated.

| Implementation | Important costs | Order | Duplicates | Null support | Thread-safe |
|---|---|---|---|---|---|
| ArrayList | get/set O(1), append amortized O(1), middle insert/remove O(n), search O(n) | index | yes | yes | no |
| LinkedList | ends O(1), index/search O(n), iterator-position insert/remove O(1) | index | yes | yes | no |
| HashSet | add/contains/remove expected O(1) | unspecified | no | one | no |
| LinkedHashSet | expected O(1) | insertion order (ordinary adds) | no | one | no |
| TreeSet | add/contains/remove O(log n) | comparator/natural | no by comparison | natural no; comparator may allow | no |
| HashMap | get/put/remove expected O(1) | unspecified | unique keys; values may repeat | one null key, null values | no |
| LinkedHashMap | expected O(1) | insertion or access | unique keys | same as HashMap | no |
| TreeMap | get/put/remove O(log n) | sorted keys | unique by comparison | null keys only with supporting comparator; null values yes | no |
| PriorityQueue | offer/poll O(log n), peek O(1), contains/remove(Object) O(n) | head by priority; iteration unspecified | yes | no | no |
| ArrayDeque | end add/remove amortized O(1), search O(n) | deque order | yes | no | no |
| Hashtable | get/put expected O(1) | unspecified | unique keys | no null keys/values | synchronized methods |
| ConcurrentHashMap | get/put expected O(1) | unspecified | unique keys | no null keys/values | yes |

### ArrayList internals

Resizable backing array with random access. When capacity is exhausted a larger array is allocated and references copied. Typical OpenJDK growth is roughly 1.5x, not an API promise. Inserting or deleting in the middle shifts elements. Capacity is allocated storage; size is number of elements. `ensureCapacity(n)` may reduce resizing; `trimToSize()` may reduce unused capacity.

```java
List<Integer> xs = new ArrayList<>(List.of(10,20,30));
xs.add(1,15); // [10,15,20,30]
xs.set(0,5);  // [5,15,20,30]
xs.remove(1); // [5,20,30]
System.out.println(xs.get(0)); // 5
```

### LinkedList internals

Doubly linked nodes store item, prev, next. No shifting/resizing; random index access traverses from nearer end. Deletion is O(1) once a node is located, but `remove(index)` must first traverse. Prefer ArrayList for indexed reads; ArrayDeque for general stack/queue operations, often with better locality.

### HashMap and HashSet

HashMap hashes the key, selects a bucket, then uses equality to distinguish entries. Modern OpenJDK HashMap uses lists and, under some collision conditions, red-black trees. Default initial capacity 16 (allocated lazily), load factor 0.75; a size exceeding threshold 12 normally triggers expansion for a 16-bucket map. Typical treeification threshold 8 and minimum capacity 64; smaller tables may resize instead. These are implementation details; logarithmic lookup is not guaranteed for every pathological key set. HashMap is not a CAS-based concurrent collection.

HashSet stores elements as keys in an internal HashMap with a shared placeholder value. Logical duplicates require compatible `equals()` and `hashCode()`. Mutating key state involved in hashing after insertion can make an entry unreachable through normal lookup.

```java
record Student(int roll) {}
Set<Student> set = new HashSet<>();
set.add(new Student(1));
set.add(new Student(1));
System.out.println(set.size()); // 1
```

A record with immutable components is useful as a key. Ordinary classes must implement equality correctly if logical duplicates are desired.

### LinkedHashSet / LinkedHashMap

These maintain linked encounter order in addition to hashing. A LinkedHashMap may be configured for access order, useful for an LRU cache (synchronization needed for concurrent use).

```java
Map<Integer,String> m = new LinkedHashMap<>(16, 0.75f, true);
m.put(1,"A"); m.put(2,"B"); m.get(1);
System.out.println(m.keySet()); // [2, 1]
```

### TreeSet and TreeMap

Sorted collections implemented using ordered tree structure (TreeSet uses a NavigableMap; TreeMap uses a red-black tree). Natural ordering or supplied Comparator defines order and whether two keys/elements are equivalent (`compare == 0`). Ordering should be consistent with equals to satisfy the general collection contract.

```java
NavigableSet<Integer> s = new TreeSet<>(List.of(10,20,30));
System.out.println(s.lower(20));   // 10
System.out.println(s.floor(20));   // 20
System.out.println(s.ceiling(25)); // 30
System.out.println(s.higher(20));  // 30
```

TreeMap offers analogous `lowerKey`, `floorKey`, `ceilingKey`, `higherKey`; subMap/headMap/tailMap return backed range views. `firstKey()` on an empty map throws NoSuchElementException.

### PriorityQueue

Binary heap ordered by natural order or comparator; default is min-heap. Only the head is guaranteed to be a least element under the chosen ordering. Iteration/printing does not guarantee sorted order.

```java
PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Comparator.reverseOrder());
maxHeap.offer(10); maxHeap.offer(30); maxHeap.offer(20);
while (!maxHeap.isEmpty()) System.out.print(maxHeap.poll()+" ");
// 30 20 10
```

### ArrayDeque

Resizable array deque; supports both ends. Prefer over legacy Stack for LIFO, and generally over LinkedList for FIFO. No null elements. Empty `poll`/`peek` returns null; empty `remove`/`element`/`pop` throws.

```java
Deque<Integer> q = new ArrayDeque<>();
q.offerLast(1); q.offerLast(2);
System.out.println(q.pollFirst()); // 1 (FIFO)
q.push(9);
System.out.println(q.pop()); // 9 (LIFO)
```

### Hashtable vs HashMap vs ConcurrentHashMap

Hashtable is legacy, synchronized at method level and disallows null. HashMap is unsynchronized and permits null. ConcurrentHashMap supports concurrent reads and updates, forbids null to avoid ambiguity with absent mappings, and provides atomic per-key operations. Modern implementations use CAS and fine-grained synchronization (e.g. bucket locks), not the old fixed-segment design. Iterators are weakly consistent. Separate get and put do not form one atomic operation.

```java
ConcurrentHashMap<String,Integer> counts = new ConcurrentHashMap<>();
counts.merge("java",1,Integer::sum); // atomic update for key
```

### Comparable vs Comparator

| Comparable<T> | Comparator<T> |
|---|---|
| Natural ordering defined by object type | External/custom ordering |
| `compareTo(T other)` | `compare(T a,T b)` |
| One natural order | Multiple alternative orders |
| Implemented in class | Separate comparator or lambda |

```java
record Student(int id, int marks) implements Comparable<Student> {
    public int compareTo(Student s) {
        int c = Integer.compare(id,s.id);
        return c != 0 ? c : Integer.compare(marks,s.marks);
    }
}
Comparator<Student> byMarks = Comparator.comparingInt(Student::marks)
        .reversed().thenComparingInt(Student::id);
List<Student> xs = new ArrayList<>();
xs.sort(byMarks);
```

`compare(a,b)` must return negative, zero or positive (not necessarily -1/0/1); comparisons must be antisymmetric in sign and transitive. Use `Integer.compare(a,b)` instead of `a-b` because subtraction can overflow. Reverse only marks before appending ascending ID tie-break. A comparator returning zero for different objects may cause TreeSet/TreeMap to treat them as duplicates; ensure this is intentional.

### Iterator vs ListIterator

Iterator: forward traversal, optional remove, `hasNext`, `next`, `forEachRemaining`. ListIterator: lists only, both directions, next/previous index, optional add/set/remove.

```java
List<Integer> xs = new ArrayList<>(List.of(1,2,3,4));
Iterator<Integer> it = xs.iterator();
while (it.hasNext()) if (it.next()%2==0) it.remove();
System.out.println(xs); // [1,3]
xs.removeIf(x -> x==1); // alternative
```

Ordinary iterators often fail fast on structural modification outside the iterator (ConcurrentModificationException), but detection is best-effort, not guaranteed. ArrayList.set is usually nonstructural. Concurrent collections may use weakly consistent or snapshot iterators.

### Collections and Arrays utilities

```java
List<Integer> xs = new ArrayList<>(List.of(3,1,2));
Collections.sort(xs);             // [1,2,3]
System.out.println(Collections.binarySearch(xs,2)); // 1
Collections.reverse(xs);          // [3,2,1]
Collections.swap(xs,0,2);          // [1,2,3]
int[] arr = {3,1,2};
Arrays.sort(arr);
System.out.println(Arrays.binarySearch(arr,4)); // -4: -(insertionPoint+1)
int[] copy = Arrays.copyOf(arr,5); // [1,2,3,0,0]
System.out.println(Arrays.toString(copy));
```

Binary search requires sorted input according to the same ordering. With duplicates the exact matching index is unspecified. `Collections.sort`, `List.sort`, `Arrays.sort` on objects are stable; primitive sorting does not promise the same algorithm. Other helpers: min/max, frequency, shuffle, rotate, fill, `Arrays.equals`, `Arrays.deepEquals`.

### Factories and mutability traps

| Expression | Size changes | set existing element | Nulls | Backing |
|---|---|---|---|---|
| `new ArrayList<>(...)` | yes | yes | allowed | independent list container |
| `Arrays.asList(array)` | no | yes | allowed | original reference array |
| `List.of(...)` (Java 9+) | no | no | rejected | unmodifiable |
| `List.copyOf(list)` (Java 10+) | no | no | rejected | independent unmodifiable snapshot of references |
| `Collections.unmodifiableList(list)` | no through view | no through view | depends on backing | live view |

`Set.of(1,1)` and `Map.of("a",1,"a",2)` throw IllegalArgumentException for duplicates; nulls rejected. Factory set/map iteration order is unspecified. `Arrays.asList(new int[]{1,2})` is a `List<int[]>` of size 1, not a list of two boxed integers.

### OA traps

```java
List<Integer> a = new ArrayList<>(List.of(10,20,30));
a.remove(1);                    // removes index 1: [10,30]
a.remove(Integer.valueOf(10));  // removes value 10: [30]
```

```java
Set<String> s = new TreeSet<>(Comparator.comparingInt(String::length));
s.add("ABC"); s.add("XYZ"); s.add("AB");
System.out.println(s.size()); // 2; ABC and XYZ compare equal
```

```java
Map<String,Integer> m = new HashMap<>();
m.putIfAbsent("a",1);           // inserts if absent or mapped to null
m.putIfAbsent("a",9);           // unchanged
m.computeIfAbsent("b",k -> 2); // compute missing/null value
m.merge("a",3,Integer::sum);   // a=4
m.merge("a",1,(old,v)->null);  // removes a
```

Use `computeIfAbsent` for grouping: `map.computeIfAbsent(key,k -> new ArrayList<>()).add(value)`. In a concurrent map this does not make mutations of an ordinary ArrayList thread-safe. Never assume HashMap iteration order or PriorityQueue traversal order.

## 3.2 Generics and Wildcards

Generics give compile-time type safety and reduce casts. `List<String>` accepts String; raw `List` discards much of that checking.

### Generic method, interface and bounded type

```java
interface Repository<T> { T find(int id); }
class Box<T> {
    private T value;
    void set(T value) { this.value=value; }
    T get() { return value; }
}
static <T> T first(List<T> xs) { return xs.get(0); }
static <T extends Number> double twice(T x) { return 2*x.doubleValue(); }
static <T extends Number & Comparable<T>> T max(T a,T b) {
    return a.compareTo(b)>=0 ? a : b;
}
```

Type parameter appears before return type of a generic method. A bound can be a class followed by multiple interfaces, or multiple interfaces. At most one class bound, first. Use wrapper types (`Integer`) rather than primitive types (`int`) as ordinary generic type arguments.

### Invariance vs arrays

```java
List<Integer> a = new ArrayList<>();
// List<Number> b = a; // ERROR
List<? extends Number> c = a;
// c.add(10); // ERROR (except null is type-allowed)
Number[] nums = new Integer[2];
// nums[0] = 3.5; // compiles but ArrayStoreException at runtime
```

`List<Integer>` is not a subtype of `List<Number>`; otherwise inserting a Double would corrupt the integer list. Arrays are covariant and reified (runtime component type known), so unsafe writes are checked at runtime. Generics are invariant and mostly erased.

### Wildcards and PECS

| Type | Read type | Write | Purpose |
|---|---|---|---|
| `List<T>` | T | T | exact known element type |
| `List<?>` | Object | no non-null value | unknown type |
| `List<? extends Number>` | Number | no non-null value | producer/read |
| `List<? super Integer>` | Object | Integer or subtype | consumer/write |

These rules describe compile-time permission; actual lists may prohibit mutation or null. An extends list is not necessarily immutable: remove/clear may still work.

```java
static double sum(List<? extends Number> xs) {
    double s=0; for (Number n : xs) s+=n.doubleValue(); return s;
}
static void addInts(List<? super Integer> xs) { xs.add(10); }
static <T> void transfer(List<? extends T> src,List<? super T> dest) {
    for (T x : src) dest.add(x);
}
```

PECS = Producer Extends, Consumer Super. If the same collection both produces and consumes an exact type, use a type parameter where possible.

### Raw types and heap pollution

```java
List<String> strings = new ArrayList<>();
List raw = strings;
raw.add(42); // unchecked warning
// String x = strings.get(0); // ClassCastException
```

Heap pollution occurs when a variable of parameterized type refers to data that violates its type assumptions. Avoid raw types and unsafe casts. Generic varargs can also introduce pollution; `@SafeVarargs` is a promise of safe implementation, not a runtime fix.

### Type erasure and bridge methods

The compiler erases an unbounded type parameter to Object and a bounded parameter to its leftmost bound, inserts casts when needed, and may generate bridge methods to preserve polymorphism.

```java
class Parent<T> { T get() { return null; } }
class Child extends Parent<String> {
    @Override String get() { return "hello"; }
}
```

Conceptually the compiler generates a synthetic bridge `Object get()` in Child that calls the String-returning method, so erased polymorphic calls work. The bridge is bytecode, not a Java source overload you can write with return type alone.

```java
// void f(List<String> xs) {}
// void f(List<Integer> xs) {} // ERROR: same erasure List
```

Most runtime objects do not know concrete type arguments, but generic declaration signatures can remain in class metadata and be inspected through reflection. `new T()` is invalid because there is no known concrete constructor; use `Supplier<T>` or an explicit factory. `new T[10]` and `new List<String>[10]` are invalid because arrays require reified component types. `new List<?>[10]` is allowed. `obj instanceof List<String>` is generally invalid when the generic test cannot be checked at runtime; `obj instanceof List<?>` works.

```java
static <T> T create(Supplier<T> factory) { return factory.get(); }
StringBuilder s = create(StringBuilder::new);
```

## 3.3 Exception Handling

### Hierarchy

```text
Object
└── Throwable
    ├── Error (unchecked) → OutOfMemoryError, StackOverflowError
    └── Exception
        ├── RuntimeException (unchecked)
        │   ├── NullPointerException
        │   ├── IllegalArgumentException
        │   ├── ArithmeticException
        │   └── IndexOutOfBoundsException
        └── Other checked exceptions
            ├── IOException → FileNotFoundException
            ├── SQLException
            └── InterruptedException
```

Checked exceptions must be caught or declared when they can escape a method. RuntimeException and Error subclasses are unchecked; Error is usually not a recoverable application condition. `throw` actually throws an exception; `throws` declares possible escaping exceptions.

```java
class InvalidBalanceException extends Exception {
    InvalidBalanceException(String msg) { super(msg); }
}
static void withdraw(int balance,int amount) throws InvalidBalanceException {
    if (amount > balance) throw new InvalidBalanceException("Insufficient funds");
}
```

Extend Exception for checked, RuntimeException for unchecked. Preserve the cause when wrapping: `throw new IllegalStateException("Load failed", e);`.

### Multi-catch and catch ordering

```java
try {
    Files.readString(Path.of("a.txt"));
    Integer.parseInt("abc");
} catch (IOException | NumberFormatException e) {
    System.out.println(e.getMessage());
}
```

Multi-catch alternatives cannot be related by subclassing (IOException | FileNotFoundException invalid). Catch more specific classes before broader classes. A multi-catch parameter cannot be reassigned.

### try-with-resources

```java
try (BufferedReader br = Files.newBufferedReader(Path.of("data.txt"))) {
    System.out.println(br.readLine());
} catch (IOException e) {
    System.out.println(e.getMessage());
}
```

Resources implement AutoCloseable. Closed automatically in reverse declaration order, even on ordinary exceptional exit. Java 9+ allows an existing final/effectively final resource variable. Closeable extends AutoCloseable, narrows close() to IOException and requires repeat close to have no effect; AutoCloseable permits broader checked exceptions and need not be idempotent.

```java
class Resource implements AutoCloseable {
    public void close() throws Exception { throw new Exception("close"); }
}
try (Resource r = new Resource()) {
    throw new Exception("body");
} catch (Exception e) {
    System.out.println(e.getMessage()); // body
    System.out.println(e.getSuppressed()[0].getMessage()); // close
}
```

The body exception remains primary; closing exceptions are suppressed. If the body succeeds, a close exception can become primary. `getCause()` is for exception chaining; `getSuppressed()` is for additional exceptions suppressed by resource cleanup or explicit suppression.

### finally and return traps

```java
static int a() {
    int x=10;
    try { return x; } finally { x=20; }
} // returns 10
static int b() {
    try { return 10; } finally { return 20; }
} // returns 20
static StringBuilder c() {
    StringBuilder s=new StringBuilder("A");
    try { return s; } finally { s.append("B"); }
} // returns reference to object now containing AB
```

Return expression evaluated before finally. A return or throw in finally overrides the pending return/exception; avoid it. Finally ordinarily runs even after return/throw, but JVM termination (System.exit/halt), process kill, power loss, or nonterminating execution can prevent it. Catch may itself throw; finally still runs normally.

### Constructors, overriding and threads

Constructors may throw checked exceptions; construction then fails and the `new` expression does not yield an object. Superclass checked exceptions must be handled according to constructor rules (often declared by the subclass constructor). Overrides cannot add broader/new checked exceptions than allowed by the overridden declaration; unchecked exceptions can be added.

`Runnable.run()` cannot declare checked exceptions; handle them internally. `Callable.call()` can throw checked exceptions, delivered by `Future.get()` as ExecutionException with cause. Uncaught exception in an ordinary thread terminates that thread, not necessarily the whole JVM. `setUncaughtExceptionHandler` can record it. Interrupt handling usually propagates InterruptedException or restores the flag with `Thread.currentThread().interrupt()` if propagation is not possible.

## 3.4 Streams API and Optional

A stream processes data through a source → intermediate operations → terminal operation. It does not store elements itself. Intermediate stages are lazy; a consumed stream cannot be reused. Use non-interfering, usually stateless functions.

```java
List<Integer> nums = List.of(5,1,2,2,4,3);
List<Integer> result = nums.stream().filter(x->x%2==0)
        .map(x->x*x).distinct().sorted().toList();
System.out.println(result); // [4,16]
```

### Common operations with examples

Assume `nums = List.of(5,1,2,2,4,3)`; use a fresh stream on each line.

| Method | Example | Result |
|---|---|---|
| filter | `nums.stream().filter(x->x>3).toList()` | [5,4] |
| map | `nums.stream().map(x->x*2).toList()` | [10,2,4,4,8,6] |
| flatMap | `Stream.of(List.of(1,2),List.of(3)).flatMap(List::stream).toList()` | [1,2,3] |
| sorted | `nums.stream().sorted().toList()` | [1,2,2,3,4,5] |
| distinct | `nums.stream().distinct().toList()` | [5,1,2,4,3] |
| limit | `nums.stream().limit(2).toList()` | [5,1] |
| skip | `nums.stream().skip(2).toList()` | [2,2,4,3] |
| peek | `nums.stream().peek(System.out::println).forEach(x->{})` | debugging side effects, not reliable business logic |
| reduce | `nums.stream().reduce(0,Integer::sum)` | 17 |
| count | `nums.stream().count()` | 6L |
| min | `nums.stream().min(Integer::compare)` | Optional[1] |
| max | `nums.stream().max(Integer::compare)` | Optional[5] |
| findFirst | `nums.stream().findFirst()` | Optional[5] |
| findAny | `nums.stream().findAny()` | some element, not specified |
| anyMatch | `nums.stream().anyMatch(x->x>4)` | true |
| allMatch | `nums.stream().allMatch(x->x>0)` | true |
| noneMatch | `nums.stream().noneMatch(x->x<0)` | true |
| collect | `nums.stream().collect(Collectors.toSet())` | set of distinct values, order unspecified |
| toList | `nums.stream().toList()` | unmodifiable list in encounter order (Java 16+) |
| groupingBy | `nums.stream().collect(Collectors.groupingBy(x->x%2))` | even/odd groups |
| partitioningBy | `nums.stream().collect(Collectors.partitioningBy(x->x%2==0))` | true:[2,2,4], false:[5,1,3] |
| toMap | `nums.stream().collect(Collectors.toMap(x->x,x->1,Integer::sum))` | frequency map |

Primitive streams avoid boxing: `IntStream.range(1,5).sum()` = 10; `rangeClosed(1,5).sum()` = 15; `nums.stream().mapToInt(Integer::intValue).average()` = OptionalDouble[2.8333...]. Use LongStream/DoubleStream for other primitives. `.boxed()` turns primitive stream into object stream.

### Lazy execution and short-circuiting

```java
Stream<Integer> s = List.of(1,2,3,4).stream().filter(x -> {
    System.out.println(x); return x%2==0;
});
// no prints before terminal operation
System.out.println(s.count()); // prints 1,2,3,4 then 2
```

However, `List.of(1,2,3).stream().peek(System.out::println).count()` may print no elements; count may use known size and skip intermediate stages that do not affect it. Never rely on peek side effects. See [Stream API count](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Stream.html#count()).

`findFirst`, `findAny`, `anyMatch`, `allMatch`, `noneMatch`, `limit` can short-circuit. `filter/map` are stateless; `distinct/sorted` are stateful. `sorted` typically needs all input before output, making it unsuitable before a limit on infinite input. `allMatch` and `noneMatch` are true on empty stream, `anyMatch` false.

`reduce(identity, accumulator)` uses a neutral identity and associative operation, especially important for parallel streams. `collect` is mutable reduction. Do not mutate a shared ArrayList from a parallel stream; use collectors. Parallel streams may be slower for small workloads, blocking I/O or ordered/stateful tasks, and generally share the common ForkJoinPool. `forEachOrdered` preserves encounter order; ordinary parallel `forEach` need not.

`Collectors.toList()` makes no guarantee of concrete type or mutability; `Stream.toList()` is unmodifiable; use `Collectors.toCollection(ArrayList::new)` for explicitly mutable list. `Collectors.toMap` without merge function throws on duplicate keys. Use explicit merge function and optionally map supplier.

### Optional

Represents possibly absent value, not a replacement for every null field or method parameter.

```java
Optional<String> opt = Optional.ofNullable(null);
System.out.println(opt.orElse("unknown"));
String a = opt.orElseGet(() -> "computed");
int len = Optional.of("Java").map(String::length).orElse(0); // 4
```

`of(x)` rejects null; `ofNullable(x)` accepts null; `empty()` creates absent. `isPresent/isEmpty`, `ifPresent`, `ifPresentOrElse`, `filter`, `map`, `flatMap`, `orElseThrow`. `orElse(expensive())` evaluates the argument even when present; `orElseGet(supplier)` runs supplier only when absent. `map` wraps result, null becomes empty; `flatMap` expects function returning Optional and avoids nested Optional. `get()` without presence may throw NoSuchElementException.

### Six interview stream problems

```java
record Employee(int id, String name, String dept, int salary) {}
List<Employee> employees = List.of(
    new Employee(1,"A","IT",80), new Employee(2,"B","HR",60),
    new Employee(3,"C","IT",80), new Employee(4,"D","HR",70));
List<Integer> data = List.of(1,2,2,3,3,3);

// 1. Frequency map
Map<Integer,Long> freq = data.stream().collect(
    Collectors.groupingBy(Function.identity(),Collectors.counting()));
// {1=1,2=2,3=3} (order unspecified)

// 2. Second highest DISTINCT salary
Optional<Integer> second = employees.stream().map(Employee::salary)
    .distinct().sorted(Comparator.reverseOrder()).skip(1).findFirst();
// Optional[70]; empty if fewer than two distinct salaries

// 3. Group by department
Map<String,List<Employee>> byDept = employees.stream().collect(
    Collectors.groupingBy(Employee::dept));

// 4. Salary descending, ID ascending
List<Employee> sorted = employees.stream().sorted(
    Comparator.comparingInt(Employee::salary).reversed()
        .thenComparingInt(Employee::id)).toList();
// IDs [1,3,4,2]

// 5. Find distinct duplicates
List<Integer> duplicates = freq.entrySet().stream()
    .filter(e->e.getValue()>1).map(Map.Entry::getKey).sorted().toList();
// [2,3]

// 6. Flatten nested lists
List<List<Integer>> nested = List.of(List.of(1,2),List.of(3,4));
List<Integer> flat = nested.stream().flatMap(List::stream).toList();
// [1,2,3,4]
```

## 3.5 Lambdas — advanced topics

A lambda is a target-typed expression implementing a functional interface. Its type depends on the assignment or invocation context.

```java
Predicate<String> p = s -> s.length()>3;
Function<String,Integer> len = String::length;
IntPredicate even = x -> x%2==0; // avoids boxing
IntUnaryOperator square = x -> x*x;
BiFunction<Integer,Integer,Integer> add = Integer::sum;
```

The same lambda shape may match multiple overloads, causing ambiguity; explicit cast or parameter types can disambiguate. A lambda cannot be assigned directly to Object without a functional-interface target. Generic functional interfaces such as `Function<T,R>` express reusable type-safe behavior.

```java
int limit = 10;
Predicate<Integer> pred = x -> x>limit;
// limit++; // ERROR: captured local must be effectively final
List<Integer> out = new ArrayList<>();
Consumer<Integer> c = x -> out.add(x); // captured reference, mutable object
```

Effectively final means assigned once, without explicit final necessarily. Fields may be read and written by lambdas; usual thread-safety rules apply. A closure captures local values/references needed later. `this` inside lambda is enclosing `this`, unlike anonymous class. Lambda object identity is unspecified; don't use lambda instances as reliable identity locks.

Checked exceptions must fit target SAM's throws clause. `Runnable` and `Function` do not allow arbitrary checked exceptions; `Callable<V>` allows Exception. Wrap/handle or define a functional interface declaring the checked exception.

```java
@FunctionalInterface
interface IOFunction<T,R> { R apply(T x) throws IOException; }
IOFunction<Path,String> read = Files::readString;
```

## 3.6 Strings — advanced interview rules

### Pool, intern and constant expressions

```java
String a = "java";
String b = new String("java");
System.out.println(a==b);       // false
System.out.println(a.equals(b)); // true
System.out.println(a==b.intern()); // true
final String x = "ja";
String y = "ja";
System.out.println(a==(x+"va")); // true: constant expression
System.out.println(a==(y+"va")); // false: nonconstant concatenation
```

`intern()` returns canonical equal String from pool (or installs the receiver if no equal pooled string exists). A final variable is a compile-time constant only if primitive/String type and initialized with a constant expression. `final String z = new String("ja")` is not one. Assigning references copies a reference during execution, not compile-time string interning.

```java
System.out.println(1+2+"3"); // 33
System.out.println("1"+2+3); // 123
System.out.println("1"+(2+3)); // 15
```

`+` is left-associative; before a String operand, numeric addition applies. Since Java 9 javac commonly uses invokedynamic for nonconstant concatenation; avoid assuming every expression explicitly uses StringBuilder.

### StringBuilder vs String

```java
StringBuilder a = new StringBuilder("hi"), b = new StringBuilder("hi");
System.out.println(a.equals(b)); // false: identity equality
System.out.println(a.toString().equals(b.toString())); // true
StringBuilder sb = new StringBuilder();
System.out.println(sb.length()); // 0
System.out.println(sb.capacity()); // 16 (default)
sb.append("abc");
System.out.println(sb.length()); // 3
```

Length is used character count; capacity is allocated character capacity. `ensureCapacity`, `setLength`, `append`, `insert`, `delete`, `reverse` useful. StringBuffer synchronizes individual methods; StringBuilder does not. StringBuilder's natural ordering (compareTo, Java 11+) is content-based and inconsistent with equals.

### Immutability and storage

String is final and cannot have its contents changed through its API. Benefits: safe sharing, stable hash keys, pooling, fewer mutable-data security risks. Not a secure secret container by itself: Strings cannot be erased explicitly and may remain in memory. Modern OpenJDK substring normally copies relevant storage rather than retaining the original backing array; old JVM versions behaved differently. `substring(begin,end)` uses inclusive begin and exclusive end, checks bounds.

Compact Strings (OpenJDK Java 9+) commonly store text internally in byte[] plus coder flag (Latin-1 for compatible text, UTF-16 otherwise); public String indexing remains UTF-16 code units. This is implementation detail, not an API contract.

```java
StringJoiner j = new StringJoiner(", ","[","]");
j.add("A").add("B");
System.out.println(j); // [A, B]
System.out.println(String.join("-","a","b")); // a-b
```

String switch compares by string content; traditional switch on null throws NPE (modern Java 21 switch can explicitly handle null in supported contexts). `switch` expressions can return a value. String comparison is case-sensitive unless explicitly using case-insensitive methods.

### Unicode

```java
String s = "😀";
System.out.println(s.length()); // 2 UTF-16 code units
System.out.println(s.codePointCount(0,s.length())); // 1 code point
System.out.println(s.codePointAt(0)); // 128512
```

`char` is a 16-bit UTF-16 code unit, not necessarily a whole Unicode character. Supplementary code points use surrogate pairs; `codePoints()` iterates code points. A user-perceived grapheme can contain multiple code points.

## 3.7 Primitive and Wrapper Classes

| primitive | wrapper |
|---|---|
| byte | Byte |
| short | Short |
| int | Integer |
| long | Long |
| float | Float |
| double | Double |
| char | Character |
| boolean | Boolean |

Wrapper objects are immutable. Boxing converts primitive to wrapper, unboxing wrapper to primitive. Null unboxing throws NullPointerException.

```java
Integer x = null;
// int y = x; // NPE
Integer a=127,b=127;
System.out.println(a==b); // true: required boxing identity for these constants
Integer c=200,d=200;
System.out.println(c==d); // typically false, may be true with larger cache
System.out.println(c.equals(d)); // true
System.out.println(c==200); // true: unboxing
System.out.println(Integer.valueOf(1).equals(Long.valueOf(1))); // false
```

Required identity for boxing certain constant expressions: true/false, char U+0000..U+007F, integral values -128..127 (byte/short/int/long). Implementations may cache more. Float/Double do not have analogous guaranteed identity cache. Do not use wrapper `==` to compare values between wrapper references.

```java
int n = Integer.parseInt("42"); // primitive
Integer o = Integer.valueOf("42"); // wrapper
int hex = Integer.parseInt("ff",16); // 255
```

Invalid or out-of-range string → NumberFormatException.

### Numeric promotion and overflow

```java
byte a=10,b=20;
int c=a+b; // promoted to int
// byte d=a+b; // ERROR
byte z=127;
z++; // -128: implicit narrowing in increment
System.out.println(Integer.MAX_VALUE+1); // -2147483648
System.out.println(Integer.MIN_VALUE-1); // 2147483647
// Math.addExact(Integer.MAX_VALUE,1); // ArithmeticException
```

Binary numeric promotion: double > float > long > int; byte/short/char usually promote to int. Integer overflow wraps modulo 2^width for arithmetic operators. `long x = 100000 * 100000;` overflows in int before widening; use `100000L * 100000`.

```java
double inf = 1.0/0.0;
double nan = 0.0/0.0;
System.out.println(inf); // Infinity
System.out.println(nan==nan); // false
System.out.println(Double.isNaN(nan)); // true
System.out.println(Double.valueOf(nan).equals(Double.valueOf(nan))); // true
```

Floating-point division by zero may yield +/-Infinity or NaN; integer division by zero throws ArithmeticException. Double.equals distinguishes +0.0 and -0.0 although primitive `==` treats them equal; wrapper NaNs compare equal via equals.

Overload trap: `f(long)` wins over `f(Integer)` for int literal; `f(Integer)` wins for Integer reference. `f(Long)` alone cannot accept int literal by implicit widening then boxing. See Advanced OOP overload resolution.

## 3.8 JVM Architecture and Memory Management

### Classloaders and lifecycle

```text
Bootstrap loader (core Java, represented by null in getClassLoader())
        ↑ parent
Platform loader (platform libraries)
        ↑ parent
Application/system loader (application classes)
```

Typical parent delegation: check already loaded → ask parent → find class locally if parent cannot. Custom classloaders may use different delegation strategies. A class is identified by binary name + defining loader; same name loaded by different loaders may be different types.

Class lifecycle: **loading → linking → initialization**. Loading obtains bytecode and creates Class representation. Linking verifies bytecode, prepares static storage/default values, resolves symbolic references (may be lazy). Initialization executes static initializers and nonconstant static field initializations, once per class initialization. Superclasses initialize first (with applicable interface rules). Active uses include new, certain static member accesses, and Class.forName with initialization enabled. Reading a compile-time constant may not initialize its declaring class.

```java
class A {
    static final int X=10;
    static int Y=20;
    static { System.out.println("init"); }
}
System.out.println(A.X); // 10; no initialization solely from this use
System.out.println(A.Y); // init, then 20
```

### JVM runtime data areas

| Area | Shared? | Purpose |
|---|---|---|
| Heap | shared | objects and arrays, GC managed |
| Method area | shared | class metadata, runtime constant pools, method data (logical JVM concept) |
| Java VM stack | per thread | stack frames for method calls |
| PC register | per thread | execution location for current nonnative method |
| Native method stack | per thread where used | native execution |

Each frame contains local-variable array, operand stack, and linkage to runtime constant pool. Java local references may be in frames; referenced objects generally reside on heap in the JVM model, but optimization may eliminate physical allocations. Stack frame lifetime normally ends on method return or exception.

HotSpot PermGen (older than Java 8) stored class metadata in a special memory region; Java 8+ Metaspace allocates much class metadata from native memory. Method area is specification abstraction, not exactly identical to Metaspace. Class objects and interned strings are heap objects in modern HotSpot.

### JIT and escape analysis

JVM may interpret bytecode initially and compile hot code to optimized native machine code. HotSpot tiered compilation uses profiling and different optimization levels. Inlining, escape analysis, scalar replacement and lock elimination may improve performance. Escape analysis determines whether an object escapes method/thread context; it does not guarantee stack allocation. JIT can deoptimize if assumptions change. Avoid benchmarks without warm-up; JMH is preferred for serious microbenchmarks.

### StackOverflowError vs OutOfMemoryError

StackOverflowError typically from excessive recursion/stack depth. OutOfMemoryError when JVM cannot allocate required memory/resource, e.g. Java heap, Metaspace, direct memory, native thread creation. Do not assume all OOME means heap exhausted.

### GC roots and memory leaks

```text
GC roots (live thread stacks, static references via live classes, JNI etc.)
        ↓
Reachable objects → retained
Unreachable objects → eligible for reclamation
```

Unreachable cycles can be collected; Java GC is not simple reference counting. Strong reachable references prevent ordinary reclamation. Soft/weak/phantom references have different policies; weakly reachable objects may have references cleared by GC, not guaranteed at a specific time. Phantom references with ReferenceQueue can aid post-mortem cleanup tracking; Cleaner is not a deterministic resource-management substitute. Use try-with-resources for files/sockets.

Memory leak examples: unbounded static cache, listener never removed, ThreadLocal retained in pooled worker threads, retained classloader through thread/context/class metadata references. Class unloading requires the defining loader and its classes to become eligible (implementation/collector dependent). Diagnose with heap dumps, retained size, dominators and reference paths; bound caches and release listeners, call ThreadLocal.remove() in finally.

`System.gc()` requests best effort; it does not force immediate collection or guarantee reclaiming a particular object. Garbage collectors such as G1/ZGC differ in implementation. Object lifetime is based on reachability, not variable scope alone or composition ownership. `finalize()` is deprecated for removal; do not use for resource cleanup.

## 3.9 Java Input/Output

### Byte vs character streams

```text
InputStream / OutputStream (bytes)
    FileInputStream, FileOutputStream
    BufferedInputStream, BufferedOutputStream
    ObjectInputStream, ObjectOutputStream
Reader / Writer (characters)
    FileReader, FileWriter
    BufferedReader, BufferedWriter
    InputStreamReader, OutputStreamWriter (bridges bytes ↔ characters)
```

Byte streams for binary data (images etc.), character streams for text using a charset. Explicit UTF-8 avoids platform-dependent encoding assumptions. Buffered streams reduce underlying I/O calls.

```java
try (BufferedReader br = new BufferedReader(new InputStreamReader(
        System.in, java.nio.charset.StandardCharsets.UTF_8))) {
    int n = Integer.parseInt(br.readLine().trim());
    System.out.println(n);
}
```

Closing this reader also closes System.in; only do so when finished with global input. Scanner is convenient tokenization/parsing, often slower than BufferedReader with manual token parsing. `nextInt()` then `nextLine()` may consume remaining line (possibly empty), not the next intended line. `readLine()` returns null at EOF.

### Serialization

Convert object graph to bytes and reconstruct it later using ObjectOutputStream/ObjectInputStream (Java native serialization). Class implements Serializable; default serialization includes nonstatic nontransient instance fields. Referenced objects must be serializable unless excluded or specially handled. It preserves graph references. Non-serializable superclass's accessible no-arg constructor runs during ordinary Serializable deserialization; serializable constructors generally do not (records and Externalizable differ).

```java
class Student implements Serializable {
    private static final long serialVersionUID=1L;
    int roll;
    String name;
    transient String password;
    Student(int roll,String name,String password) {
        this.roll=roll; this.name=name; this.password=password;
    }
}
try (ObjectOutputStream out = new ObjectOutputStream(
        Files.newOutputStream(Path.of("student.ser")))) {
    out.writeObject(new Student(1,"A","secret"));
}
try (ObjectInputStream in = new ObjectInputStream(
        Files.newInputStream(Path.of("student.ser")))) {
    Student s = (Student)in.readObject();
    System.out.println(s.password); // null (default deserialization)
}
```

`serialVersionUID` identifies serialization version compatibility; mismatch can throw InvalidClassException. Explicit ID helps control evolution but cannot make incompatible changes safe. Never deserialize untrusted native Java data without robust controls; prefer structured formats and validation for backend APIs. `transient` is not encryption.

### NIO Path and Files

```java
Path p = Path.of("data.txt");
Files.writeString(p,"Hello\n");
String text = Files.readString(p);
try (Stream<String> lines = Files.lines(p)) {
    System.out.println(lines.count());
}
System.out.println(Files.exists(p));
```

Path represents filesystem path, Files supplies static operations: createDirectories, copy, move, deleteIfExists, size, list, walk, readAllLines. Streams from Files.lines/list/walk require closing. For large files prefer streaming instead of loading everything into memory. NIO channels/buffers support more advanced I/O (ByteBuffer, FileChannel); not every NIO operation is nonblocking.

`flush()` pushes buffered data to underlying stream but does not close it or guarantee durable disk write; `close()` releases resources and output streams/writers usually flush pending data. try-with-resources makes cleanup reliable on ordinary exceptions.

## Quick revision — frequently missed OA answers

| Question | Answer |
|---|---|
| Can List<Integer> be assigned to List<Number>? | No, generic invariance |
| Can `List<? extends Number>` accept Integer? | No non-null insertion through that reference |
| What does compareTo=0 mean to TreeSet? | Duplicate by ordering |
| Is HashMap iterator fail-fast guaranteed? | No, best effort |
| Does PriorityQueue iteration give sorted values? | No |
| Does `finally` return override try return? | Yes; avoid finally return |
| Can a stream be reused? | No |
| Does count always execute peek? | No |
| Is `Stream.toList()` mutable? | No |
| Does `Integer a=200,b=200` always give a!=b? | Not guaranteed |
| Does System.gc force reclamation? | No |
| Is a transient field automatically encrypted? | No |

## Reference reading
- [Collections Framework overview](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/doc-files/coll-overview.html)
- [Stream API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/Stream.html)
- [Stream package](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/stream/package-summary.html)
- [JLS types and generics](https://docs.oracle.com/javase/specs/jls/se25/html/jls-4.html)
- [JLS exceptions](https://docs.oracle.com/javase/specs/jls/se25/html/jls-11.html)
- [JVM specification runtime areas](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html)
- [Java 21 API](https://docs.oracle.com/en/java/javase/21/docs/api/index.html)
