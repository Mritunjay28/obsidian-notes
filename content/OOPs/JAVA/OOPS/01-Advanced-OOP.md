---
share: true
---

# Advanced OOP — Additional Java Notes

> Java 17/21 baseline. Newer rules explicitly marked. Code snippets are independent examples; statements belong inside a suitable method and imports such as `java.util.*`, `java.io.*` are assumed where needed. Lines marked ERROR are intentionally invalid. Design-pattern theory is deferred to LLD.

## 2.1 Abstraction and Polymorphism

### Covariant return types

An overriding instance method may return a subtype of the parent method's reference return type. This allows a more specific result without changing the method's parameter list.

```java
class Animal {}
class Dog extends Animal {}
class Parent {
    Animal getAnimal() { return new Animal(); }
}
class Child extends Parent {
    @Override Dog getAnimal() { return new Dog(); }
}
```

`Parent p = new Child(); Animal a = p.getAnimal();` invokes Child's method, but the expression's compile-time type is `Animal`. Primitive return types must match exactly; `int` cannot be overridden with `long` or `Integer`. `void` must remain `void`.

### Overloading: return type alone is not sufficient

```java
int add(int a, int b) { return a+b; }
// double add(int a, int b) { return a+b; } // ERROR
```

The Java method signature includes the method name and parameter types (with generic signature rules), not its return type, access modifier or throws clause. The compiler cannot distinguish these declarations as overloads.

### Overload resolution

The compiler first tries applicable fixed-arity methods without boxing/unboxing, then applicable fixed-arity methods with boxing/unboxing, then variable-arity invocation. Within the first successful phase it chooses the most specific applicable method; if no unique most specific method exists, compilation fails.

```java
void show(long x) { System.out.println("long"); }
void show(Integer x) { System.out.println("Integer"); }
void show(int... x) { System.out.println("varargs"); }
// show(10); // long
```

| Call | Reason |
|---|---|
| `show(10)` | int widens to long before boxing is considered |
| `show(Integer.valueOf(10))` | Integer exact match |
| `show(1, 2)` | varargs only applicable method |
| `show()` | empty varargs array |

Primitive widening: `byte → short → int → long → float → double`, and `char → int → long → float → double`. No implicit narrowing of an int argument to byte. Boxing followed by reference widening is possible (`int → Integer → Number`); primitive widening followed by boxing (`int → long → Long`) is not an implicit method invocation conversion. Unboxing followed by primitive widening is possible.

**Null ambiguity:**

```java
void print(Object x) { System.out.println("Object"); }
void print(String x) { System.out.println("String"); }
// print(null); // String: more specific
```

If the overloads instead accept `String` and `Integer`, `print(null)` is ambiguous because neither type is a subtype of the other. `print((String) null)` resolves it. A primitive parameter cannot directly accept the null literal, but unboxing a null wrapper throws NPE.

### Overloading + overriding together

```java
class A {
    void f(Object x) { System.out.println("A Object"); }
    void f(String x) { System.out.println("A String"); }
}
class B extends A {
    @Override void f(Object x) { System.out.println("B Object"); }
    @Override void f(String x) { System.out.println("B String"); }
    void f(Integer x) { System.out.println("B Integer"); }
}
A a = new B();
a.f("hi");            // B String
a.f((Object) "hi");   // B Object
a.f(10);              // B Object (boxing + reference widening)
```

First, the compiler selects an overload using declared receiver and argument types. Next, the JVM selects the overriding instance implementation using the actual receiver object. The `B.f(Integer)` overload is not in A's visible overload set.

### Overriding restrictions

| Rule | Allowed? |
|---|---|
| Widen access (protected → public) | Yes |
| Narrow access (public → protected) | No |
| Same or covariant reference return | Yes |
| New/broader checked exception | No |
| Same/narrower checked exception or none | Yes |
| New unchecked exception | Yes |
| Override final method | No |
| Override private method | No; a same-name child declaration is unrelated |
| Override static method | No; compatible static declarations hide |
| Change static to instance or vice versa in overriding/hiding relationship | No |

```java
class A {
    protected void read() throws java.io.IOException {}
}
class B extends A {
    @Override public void read() throws java.io.FileNotFoundException {}
}
```

A child cannot declare `throws Exception` here. It may omit `throws` entirely or throw `IllegalArgumentException`. Use `@Override` to catch signature mistakes. Package-private methods are only inherited where access rules permit.

### Upcasting, downcasting and instanceof

```java
class Animal { void sound() { System.out.println("Animal"); } }
class Dog extends Animal {
    @Override void sound() { System.out.println("Bark"); }
    void fetch() { System.out.println("Fetch"); }
}
class Cat extends Animal {}
Animal a = new Dog();     // implicit upcast
a.sound();                // Bark
// a.fetch();             // ERROR: declared type Animal
Dog d = (Dog) a;          // explicit downcast
d.fetch();
Animal c = new Cat();
// Dog wrong = (Dog) c;   // ClassCastException at runtime
if (c instanceof Dog dog) { dog.fetch(); } // not executed (Java 16+)
```

Casting changes the type through which the reference is viewed, not the object. Upcasting is safe; downcasting requires the actual object to be compatible. `null instanceof Dog` is false; `(Dog) null` is null. Casting between statically incompatible types can fail to compile rather than fail at runtime.

### Calling the parent implementation

```java
class A { void show() { System.out.print("A "); } }
class B extends A {
    @Override void show() {
        super.show();
        System.out.print("B");
    }
}
new B().show(); // A B
```

`super.show()` deliberately calls the inherited superclass implementation instead of dispatching back to the current override.

### Abstract class FAQs

- An abstract class may have zero abstract methods; it still cannot be directly instantiated. It can contain constructors, concrete methods, static methods and fields.
- Constructors are not inherited, therefore cannot be overridden. They can be overloaded and invoked through `this()` or `super()`.
- An abstract method must be implementable by a subtype: `private` prevents overriding, `final` forbids overriding, and `static` has no instance overriding. Those combinations are illegal on abstract methods.
- An abstract subclass may leave inherited abstract methods unimplemented. A concrete subclass must supply or inherit their implementations.

## 2.2 Constructors

| Constructor | Meaning |
|---|---|
| Default | Compiler-generated only when no constructor is declared (ordinary classes) |
| Explicit no-arg | Programmer writes `Student() { ... }` |
| Parameterized | Takes values needed to initialize an object |
| Copy | Programmer-defined constructor accepting another object of same type |
| Private | Restricts direct construction; useful for factories or utility classes |

```java
class Student {
    String name;
    int roll;
    Student() { this("Unknown", 0); }
    Student(String name, int roll) {
        this.name = name;
        this.roll = roll;
    }
    Student(Student other) { this(other.name, other.roll); }
}
```

Copy constructors are not built into Java. This one is sufficient for immutable String and primitive fields; mutable fields require explicit copying if independent state is wanted.

```java
class Utility {
    private Utility() {}
    static int square(int x) { return x*x; }
}
```

A constructor has no return type, not even `void`. A method declared `void Student()` is an ordinary method. If you define only a parameterized constructor, `new Student()` is not automatically available.

### Implicit super() and constructor chaining

```java
class A { A(int x) {} }
class B extends A {
    B() { super(10); }
}
```

Without the explicit `super(10)`, B's constructor would attempt an implicit `super()` and fail because A has no accessible no-argument constructor. `this(...)` delegates within the same class; the chain must eventually reach a superclass constructor. Direct or indirect cycles are compilation errors.

```java
class Bad {
    // Bad() { this(1); }
    // Bad(int x) { this(); } // ERROR: recursive constructor invocation
}
```

**Version note:** In Java 17/21, explicit `this(...)` or `super(...)` must be the first statement. Java 25 permits a restricted prologue before it, including parameter validation; access to the object under construction is restricted. See [Flexible Constructor Bodies](https://docs.oracle.com/en/java/javase/25/language/flexible-constructor-bodies.html).

### Initialization order — most important OA

```java
class A {
    static { System.out.print("AS "); }
    { System.out.print("AI "); }
    A() { System.out.print("AC "); }
}
class B extends A {
    static { System.out.print("BS "); }
    { System.out.print("BI "); }
    B() { System.out.print("BC "); }
}
new B();
new B();
```

Output: `AS BS AI AC BI BC AI AC BI BC ` (assuming first active use).

1. Superclass static initialization before subclass static initialization, once per class initialization.
2. Allocate object and give instance fields default values.
3. Execute superclass constructor chain; each class's instance field initializers and blocks run in textual order before its ordinary constructor body (traditional constructor model).
4. Execute subclass instance initializers and constructor body. `this()` chaining does not repeat instance initialization.

### Dangerous: calling overridable methods from constructors

```java
class A {
    A() { print(); }
    void print() {}
}
class B extends A {
    int x = 10;
    @Override void print() { System.out.println(x); }
}
new B(); // 0
```

Dynamic dispatch calls B's `print()` before B's field initializer executes. Avoid overridable calls and leaking `this` from constructors; use private/final helpers or explicit post-construction initialization.

## 2.3 Encapsulation and Inheritance

### Association, dependency, composition and delegation

Association is a persistent structural relationship; dependency is a use of another type, often through a parameter or local variable. Aggregation represents a shared/independent part; composition represents strong conceptual ownership. Java GC uses reachability, not UML diamonds.

```java
class Teacher {
    private final List<Student> students = new ArrayList<>();
    void addStudent(Student s) { students.add(s); } // association
}
class Student {}
class Printer { void print(String s) { System.out.println(s); } }
class Report {
    void export(Printer p) { p.print("Report"); } // dependency
}
class Engine { void start() { System.out.println("Start"); } }
class Car {
    private final Engine engine = new Engine(); // composition intent
    void start() { engine.start(); }             // delegation
}
```

UML notation: `A --> B` association; `A ..> B` dependency; `Whole o-- Part` aggregation; `Whole *-- Part` composition; `Child --|> Parent` inheritance.

### Inheritance vs composition

Use inheritance for a genuine IS-A relationship where the subtype can honor the parent's contract; composition for HAS-A and independently replaceable collaborators. Delegation forwards work to the collaborator. Tight coupling means changes in one component easily force changes elsewhere; loose coupling minimizes such assumptions. High cohesion means a class's responsibilities are closely related; low cohesion mixes unrelated responsibilities. Detailed Liskov, DI and composition-over-inheritance design examples belong in your LLD section.

### Cross-package protected access

```java
// p1/A.java
package p1;
public class A { protected int x = 10; }
```
```java
// p2/B.java
package p2;
import p1.A;
public class B extends A {
    void test(B b, A a) {
        System.out.println(this.x); // valid
        System.out.println(b.x);    // valid
        // System.out.println(a.x); // ERROR
    }
}
```

Inside a subclass in another package, protected instance members are accessible through `this`, `super`, or a receiver whose compile-time type is that subclass or its subtype, not through an arbitrary superclass reference. Within the declaring package, protected is also package-accessible.

## 2.4 Objects and Classes

### Identity vs equality

`==` on references tests whether they refer to the same object (or both null). `equals()` tests the class-defined logical equality; Object's default implementation tests identity. `hashCode()` is not an address and different objects may have the same hash.

### equals contract

For non-null references x, y, z: reflexive (`x.equals(x)`), symmetric (`x.equals(y) == y.equals(x)`), transitive (x=y and y=z imply x=z), consistent while equality-relevant state is unchanged, and `x.equals(null)` false. Equal objects must have equal hash codes; unequal objects may collide. A hash code should be consistent while equality-relevant data stays unchanged.

```java
final class Student {
    private final int roll;
    private final String name;
    Student(int roll, String name) { this.roll=roll; this.name=name; }
    @Override public boolean equals(Object obj) {
        if (this == obj) return true;
        if (!(obj instanceof Student s)) return false;
        return roll == s.roll;
    }
    @Override public int hashCode() { return Integer.hashCode(roll); }
    @Override public String toString() { return roll + " " + name; }
}
```

`Objects.equals(a,b)` is null-safe; `Objects.hash(a,b)` combines fields (varargs boxing/array overhead possible); use the same equality-relevant fields in both methods. `System.identityHashCode(obj)` returns the identity-based hash regardless of overridden `hashCode`, not a unique address.

### getClass() vs instanceof

`getClass() == obj.getClass()` requires exact runtime class equality; `instanceof` permits subtypes. If a parent accepts child objects but the child compares additional state, symmetry/transitivity can break. Final value classes and composition avoid the problem. There is no universal choice: decide what equality means and enforce the contract across the hierarchy.

### Cloning and copies

```java
class Box implements Cloneable {
    int[] data = {1,2};
    @Override public Box clone() {
        try { return (Box) super.clone(); }
        catch (CloneNotSupportedException e) { throw new AssertionError(e); }
    }
    Box() {}
    Box(Box other) { data = other.data.clone(); }
}
Box a = new Box();
Box b = a.clone();
b.data[0] = 9;
System.out.println(a.data[0]); // 9: shallow copy
Box c = new Box(a);
c.data[0] = 20;
System.out.println(a.data[0]); // 9: independent array
```

`Object.clone()` does a field-by-field copy; constructors are not called by that operation. `Cloneable` is a marker interface; it does not declare `clone()`. Ordinary non-Cloneable objects calling `Object.clone()` throw `CloneNotSupportedException`. A deep copy recursively copies owned mutable data; shared immutable values can be reused. Copy constructors/factories usually give clearer control, especially with nested mutable objects or cycles.

## 2.5 Java Interfaces

### Most-specific default method

```java
interface A { default void show() { System.out.println("A"); } }
interface B extends A { @Override default void show() { System.out.println("B"); } }
class C implements A, B {}
new C().show(); // B
```

A more-specific inherited default wins. Unrelated conflicting defaults require a class override; a suitable concrete superclass instance method wins over interface defaults. An abstract superclass declaration may require the concrete subclass to supply an implementation.

```java
interface Readable { void read(); }
interface Writable { void write(); }
interface ReadWrite extends Readable, Writable {}
```

Interfaces may extend multiple interfaces; classes extend at most one class but may implement multiple interfaces. Interface fields are implicitly `public static final`; interface methods can be abstract, default, static or private (Java 9+ for private). Static interface methods are called using the declaring interface name and are not inherited by implementing classes.

### Marker interfaces and functional interfaces

A marker interface communicates a type-level capability, e.g. `Serializable`, `Cloneable`, `RandomAccess`. It need not declare methods. A functional interface has a single logical abstract method (compatible inherited declarations can count as one); public Object-method signatures do not count.

```java
@FunctionalInterface
interface Task {
    void run();
    boolean equals(Object o); // does not add a SAM
    default void log() {}
}
Task t = () -> System.out.println("Run");
```

### Sealed interfaces (Java 17+)

```java
sealed interface Shape permits Circle, OpenShape {}
final class Circle implements Shape {}
non-sealed interface OpenShape extends Shape {}
```

Permitted direct subtypes must be final, sealed or non-sealed (records are implicitly final; interfaces cannot be final). A sealed hierarchy controls extension and is useful for exhaustive pattern matching. A sealed interface cannot be a functional interface. Detailed interface segregation and DI examples are deferred to LLD; in Java they rely on declaring dependencies using interface types rather than concrete implementation types.

## 2.6 Keywords — advanced rules

| Keyword | Meaning / trap |
|---|---|
| `final` | Assign variable once; no overriding of final method, no extending final class |
| `super` | Access parent constructor, hidden field or overridden method |
| `this` | Current instance; not available in static context |
| `instanceof` | Runtime type check; false for null; pattern matching since Java 16 |
| `transient` | Excludes instance field from default Java serialization |
| `volatile` | Visibility and ordering, not atomic compound updates |
| `synchronized` | Monitor acquisition and release; mutual exclusion and visibility |
| `native` | Method implemented outside Java, e.g. via JNI; no Java method body |
| `sealed` / `permits` | Restrict direct subtype set (Java 17+) |
| `non-sealed` | Allows unrestricted further extension of a permitted subtype |

```java
class User {
    final int id; // blank final
    User(int id) { this.id = id; }
    User self() { return this; }
    void register(List<User> users) { users.add(this); }
}
final List<Integer> xs = new ArrayList<>();
xs.add(1); // valid: object mutable
// xs = new ArrayList<>(); // ERROR
```

Blank final instance fields must be definitely assigned by each constructor path (or initializer); blank static finals by static initialization. `synchronized void f()` locks `this`; `static synchronized void f()` locks the class object. Those are different monitors. `volatile int count; count++;` is read-modify-write and not atomic. A transient field may still be written by custom serialization logic. Static fields are not part of default object serialization.

## 2.7 Immutable Classes

### Read-only views vs independent unmodifiable copies

```java
List<String> original = new ArrayList<>(List.of("A"));
List<String> view = Collections.unmodifiableList(original);
List<String> copy = List.copyOf(original); // Java 10+
original.add("B");
System.out.println(view); // [A, B]
System.out.println(copy); // [A]
// view.add("C"); // UnsupportedOperationException
// copy.add("C"); // UnsupportedOperationException
```

`unmodifiableList` is a wrapper backed by the original and may contain nulls if original supports them. `List.copyOf` creates an unmodifiable snapshot of references, rejects null elements, and may reuse a suitable already-unmodifiable list. Neither deep-copies elements.

```java
List<StringBuilder> builders = List.of(new StringBuilder("A"));
builders.get(0).append("B");
System.out.println(builders); // [AB]
```

### Defensive copy and deep immutability

```java
final class Marks {
    private final int[] scores;
    Marks(int[] scores) { this.scores = scores.clone(); }
    int[] getScores() { return scores.clone(); }
}
```

Copy mutable input and mutable output. For collections of mutable objects, clone/copy each element or convert it to an immutable value, not just the collection container. A final reference cannot be reassigned; a read-only view restricts operations through one reference; an immutable object has no externally observable mutable state.

### Records (Java 16+)

```java
record Student(int roll, List<String> subjects) {
    Student { subjects = List.copyOf(subjects); }
}
```

Records provide component accessors (`roll()`), canonical constructor, equals/hashCode/toString and final component fields. Records are implicitly final but only shallowly immutable by default. The compact constructor makes the list independently unmodifiable; String elements are immutable. If a record holds an array, copy both on construction and accessor; generated equality for array components uses reference equality, not element equality.

## 2.8 Nested Classes

| Feature | Anonymous class | Lambda |
|---|---|---|
| Target | Interface or class | Functional interface |
| `this` | Anonymous object | Enclosing instance |
| Own fields/methods | Can declare | No class body |
| Local capture | Final/effectively final | Final/effectively final |

```java
class Outer {
    void test() {
        Runnable a = new Runnable() {
            public void run() { System.out.println(this.getClass()); }
        };
        Runnable b = () -> System.out.println(this.getClass());
        a.run(); // anonymous class runtime type
        b.run(); // Outer runtime type (for a plain Outer instance)
    }
}
```

A non-static inner class has an associated enclosing instance; retaining it may retain its outer object. A static nested class has no implicit outer instance. A nested class declared in an interface is implicitly public and static. Avoid capturing large objects in long-lived callbacks unnecessarily.

```java
int x = 10;
Runnable r = () -> System.out.println(x);
// x++; // ERROR if capture is present: x not effectively final
List<Integer> list = new ArrayList<>();
Runnable add = () -> list.add(1); // reference unchanged; object may mutate
```

## 2.9 Enums

An enum represents a fixed set of named instances. Enum constructors cannot be public/protected; enum constants are created by the runtime's class initialization. Enums cannot extend another class (already extend Enum), but can implement interfaces.

```java
interface Billable { int cost(); }
enum Plan implements Billable {
    BASIC(100), PRO(200), PREMIUM(500) {
        @Override public int cost() { return super.cost() - 50; }
    };
    private final int price;
    Plan(int price) { this.price = price; }
    public int cost() { return price; }
}
System.out.println(Plan.PREMIUM.cost()); // 450
```

| Method | Example/result |
|---|---|
| `values()` | array of constants in declaration order |
| `valueOf("PRO")` | PRO; case-sensitive, invalid name throws IllegalArgumentException |
| `name()` | declared name, `PRO` |
| `ordinal()` | zero-based position (do not persist as stable ID) |
| `toString()` | name by default; can override |
| `==` | safe identity comparison for enum constants, even with null |

```java
EnumSet<Plan> allowed = EnumSet.of(Plan.BASIC, Plan.PRO);
EnumMap<Plan,Integer> prices = new EnumMap<>(Plan.class);
prices.put(Plan.BASIC, 100);
```

EnumSet uses compact bit-vector representation; EnumMap is backed by an enum-indexed array. Both iterate in enum declaration order. EnumSet rejects null; EnumMap rejects null keys but permits null values.

```java
Plan p = Plan.PRO;
int limit = switch (p) {
    case BASIC -> 1;
    case PRO -> 5;
    case PREMIUM -> 10;
}; // switch expression Java 14+
```

Traditional switch uses `case BASIC:` and often needs `break`; switch expressions return values and must be exhaustive. A null enum selector ordinarily throws NPE unless an appropriate `case null` is provided in modern pattern switch (Java 21+).

Enum Singleton syntax (design trade-offs in LLD): `enum Singleton { INSTANCE; }`. Enum constants have JVM-managed construction and Java serialization preserves their identity within the relevant classloader.

### Rapid interview revision

- Which type selects overloads? Compile-time declared types. Which selects overrides? Actual receiver type.
- Can a class override with a broader checked exception? No.
- Can an abstract class have a constructor? Yes.
- Why is `equals()` alone insufficient for HashMap? Equal keys must have equal hashes.
- Are records automatically deeply immutable? No.
- Can a private method be overridden? No.
- Are static methods polymorphic by receiver runtime type? No.
- Is `final List` immutable? No.

### Reference reading
- [Java Language Specification: classes](https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html)
- [JLS: interfaces](https://docs.oracle.com/javase/specs/jls/se25/html/jls-9.html)
- [JLS: expressions and overload resolution](https://docs.oracle.com/javase/specs/jls/se25/html/jls-15.html)
- [Object API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Object.html)
