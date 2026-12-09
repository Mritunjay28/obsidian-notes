---
share: true
---

# Multithreading and Concurrent Collections — Additional Java Notes

> Java 17/21 baseline. Examples use independent snippets with imports `java.util.*`, `java.util.concurrent.*`, `java.util.concurrent.atomic.*`, `java.util.concurrent.locks.*` as needed. Methods and statements belong inside suitable classes/methods. Output ordering is not guaranteed unless synchronization establishes it.

## 4.1 Concurrency vs Parallelism; daemon vs user threads

Concurrency means multiple tasks can make progress during overlapping periods; parallelism means tasks execute simultaneously on different execution resources. A single CPU core may time-slice concurrent tasks; multiple cores can execute tasks in parallel. Asynchronous programming means the caller need not wait immediately for completion; it does not necessarily imply parallel execution.

Platform user threads keep the JVM alive. The JVM may exit once no live non-daemon threads remain. Daemon threads are suitable for background work that need not complete before exit; do not rely on them for essential persistence or cleanup. `setDaemon(true)` must be called before starting a platform thread. Java 21 virtual threads are always daemon threads; join them or otherwise keep their controlling user thread alive when results matter.

```java
Thread t = new Thread(() -> System.out.println("background"));
t.setDaemon(true);
t.start();
t.join(); // ensures this task completes before caller continues
```

## 4.2 Thread lifecycle and state questions

```text
NEW --start()--> RUNNABLE --terminates--> TERMINATED
                    |
                    +-- intrinsic monitor unavailable --> BLOCKED
                    +-- wait()/join()/park() ------------> WAITING
                    +-- sleep()/timed wait/join/park ----> TIMED_WAITING
```

A runnable thread can be executing or ready for CPU time; Java does not expose separate RUNNING state. BLOCKED specifically means waiting to enter/reenter a synchronized monitor, not every kind of waiting. A thread waiting for a ReentrantLock may be WAITING or TIMED_WAITING instead. After `Object.wait` is notified, it must reacquire the monitor, potentially becoming BLOCKED. `sleep` does not release monitors; `wait` releases the monitor of the object waited on. A thread can be started only once.

```java
Thread t = new Thread(() -> {});
System.out.println(t.getState()); // NEW
t.start();
t.join();
System.out.println(t.getState()); // TERMINATED
```

Immediately after start, state is a snapshot and could already be TERMINATED for a short task. Calling run() directly does not start a new thread or transition the target Thread from NEW. `getState()` is for observation, not a synchronization mechanism.

## 4.3 Interrupt flag and cancellation

Interruption is cooperative: it requests a thread to respond, not forcibly stop it.

| Method | Effect |
|---|---|
| `t.interrupt()` | requests interruption of t |
| `t.isInterrupted()` | reads t's status, does not clear |
| `Thread.interrupted()` | reads and clears current thread's status |
| `sleep`, `wait`, `join` | throw InterruptedException and clear status on interruption |

```java
Thread.currentThread().interrupt();
System.out.println(Thread.currentThread().isInterrupted()); // true
System.out.println(Thread.interrupted()); // true, clears flag
System.out.println(Thread.interrupted()); // false
```

```java
Thread worker = new Thread(() -> {
    for (int i=1;i<=5;i++) {
        if (Thread.currentThread().isInterrupted()) return;
        System.out.println(i);
        try { Thread.sleep(500); }
        catch (InterruptedException e) {
            Thread.currentThread().interrupt(); // preserve signal
            return;
        }
    }
});
worker.start();
// worker.interrupt(); // timing determines how many numbers appear
```

If interruption occurs during sleep after printing 4, the catch returns and 5 is not printed. If interrupt arrives after the next check, output may differ. When interrupted while entering an intrinsic monitor, a thread generally cannot cancel that acquisition; use `lockInterruptibly()` for interruptible explicit lock acquisition. Future.cancel(true) attempts to interrupt the running task if applicable; cancellation is not a guarantee that code stops.

## 4.4 Java Memory Model, happens-before, safe publication

JMM specifies what values threads may observe and which reorderings are permitted. A data race exists when conflicting accesses (at least one write) are not ordered by happens-before. Visibility is seeing writes; atomicity is indivisible execution; ordering constrains observable execution order.

**Happens-before rules:**

- Earlier actions in a thread happen-before later actions according to program order.
- Unlock of a monitor happens-before a subsequent lock of the same monitor.
- A volatile write happens-before subsequent reads of that same volatile variable.
- A call to Thread.start happens-before actions in the started thread.
- Actions in a thread happen-before another thread successfully detecting its termination (e.g. join returns after termination).
- Happens-before is transitive; concurrency utilities provide additional documented guarantees.

```java
class Message {
    int data;
    volatile boolean ready;
    void publish() { data=42; ready=true; }
    void consume() {
        if (ready) System.out.println(data); // 42 if sees publish's true, no other writes
    }
}
```

Writing data before the volatile ready flag and observing that write establishes ordering and visibility of data. Without synchronization, a flag loop may never observe changes; infinite looping is possible, not guaranteed. Volatile does not literally guarantee CPU cache bypass and does not make `count++` atomic.

Safe publication = make an object's initialized state visible through a happens-before relationship. Use static initialization, a volatile reference, locks, or safe concurrent handoff. Properly constructed final fields have special visibility guarantees; do not leak `this` before construction completes. Final references do not make later mutations of referred objects safe.

## 4.5 Monitors, reentrancy, mutable references

Java synchronized monitors are reentrant: a thread holding a lock may acquire it again, and releases match acquisitions. ReentrantLock is also reentrant. Lock the same monitor for all accesses protecting the same invariant.

```java
class Counter {
    private final Object lock = new Object();
    private int value;
    void increment() {
        synchronized(lock) { value++; }
    }
    int read() {
        synchronized(lock) { return value; }
    }
}
```

Avoid mutable lock references: if `lock = new Object()` is allowed while other threads synchronize on its old value, two threads may enter supposedly exclusive regions using different monitors. Use a private final lock object, not publicly accessible shared Strings or cached Integer objects. `synchronized` on this and static synchronized on the class object use different locks. Use `try/finally` with explicit locks:

```java
Lock lock = new ReentrantLock();
lock.lock();
try { /* critical section */ }
finally { lock.unlock(); }
```

With tryLock, release only if acquired. With Semaphore, release only a successfully acquired permit (unless deliberately increasing permits as part of its design).

## 4.6 Wait/notify: spurious wakeups and lost notifications

`wait`, `notify`, and `notifyAll` require ownership of the same object's monitor, otherwise IllegalMonitorStateException. `wait()` releases that monitor and reacquires before returning. `notify()` chooses an arbitrary waiter; not necessarily random or FIFO. A notification when no waiter exists is not retained. Spurious wakeups are legal, and another thread may invalidate the condition before the awakened waiter reacquires the lock.

Always check the condition in a while loop under the monitor, modify state under that monitor, and signal after changes. Use notifyAll when multiple conditions/waiters may be involved. Sleep is not a replacement for condition waiting.

```java
class Buffer {
    private final Queue<Integer> queue = new ArrayDeque<>();
    private final int capacity = 3;
    synchronized void put(int x) throws InterruptedException {
        while (queue.size() == capacity) wait();
        queue.add(x);
        notifyAll();
    }
    synchronized int take() throws InterruptedException {
        while (queue.isEmpty()) wait();
        int x = queue.remove();
        notifyAll();
        return x;
    }
}
```

This monitor-based bounded buffer handles multiple producers/consumers with one lock; production code often uses BlockingQueue directly. The wait loop is essential for both spurious wakeups and racing consumers.

## 4.7 Synchronization utilities

| Tool | Meaning | Typical use |
|---|---|---|
| CountDownLatch | One-shot count reaches zero | Wait for N workers or startup steps |
| CyclicBarrier | Fixed set of parties meets repeatedly | Phase-based computation |
| Phaser | Reusable phase barrier with dynamic parties | Complex multi-phase tasks |
| Semaphore | Limits concurrent permits | Bound DB/API/resource access |
| ReentrantLock | Explicit reentrant exclusive lock | Interruptible/timed acquisition |
| ReadWriteLock | Multiple readers or one writer | Read-heavy shared state |

```java
CountDownLatch done = new CountDownLatch(2);
Runnable work = () -> {
    try { System.out.println("working"); }
    finally { done.countDown(); }
};
new Thread(work).start();
new Thread(work).start();
done.await();
System.out.println("both finished");
```

A latch cannot reset. CyclicBarrier blocks participating threads at `await()`, trips when all arrive, can run a barrier action, and can become broken on failures/interruption.

```java
CyclicBarrier barrier = new CyclicBarrier(2,
    () -> System.out.println("phase done"));
Runnable task = () -> {
    try { barrier.await(); /* next phase */ }
    catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    catch (BrokenBarrierException e) { throw new IllegalStateException(e); }
};
new Thread(task).start(); new Thread(task).start();
```

```java
Phaser phaser = new Phaser(1); // coordinator
phaser.register(); // worker
Thread t = new Thread(() -> {
    try { /* phase 0 work */ phaser.arriveAndAwaitAdvance(); }
    finally { phaser.arriveAndDeregister(); }
});
t.start();
phaser.arriveAndAwaitAdvance();
phaser.arriveAndDeregister();
t.join();
```

Semaphore permits need not have owning threads. Acquire before accessing resource, release in finally after successful acquire:

```java
Semaphore sem = new Semaphore(3);
sem.acquire();
try { /* use limited resource */ }
finally { sem.release(); }
```

## 4.8 Lock-free concurrency: ABA, AtomicStampedReference, LongAdder

Compare-and-set (CAS) atomically updates a value only if it matches the expected value. CAS loops retry after contention; lock-free does not mean wait-free (individual threads may starve).

ABA: a value changes A → B → A while one thread is paused. A later CAS expecting A succeeds, even if the intervening change should matter (e.g. linked structure mutation). Version stamps can distinguish changes.

```java
AtomicStampedReference<String> ref = new AtomicStampedReference<>("A",0);
int[] stamp = new int[1];
String expected = ref.get(stamp);
ref.compareAndSet("A","B",0,1);
ref.compareAndSet("B","A",1,2);
boolean ok = ref.compareAndSet(expected,"C",stamp[0],stamp[0]+1);
System.out.println(ok); // false: stamp no longer 0
```

AtomicReference CAS compares references by identity, not equals. AtomicStampedReference also compares expected stamp. Use an appropriate stamping strategy; finite stamps can wrap.

```java
AtomicInteger count = new AtomicInteger();
count.incrementAndGet(); // returns new value
LongAdder adder = new LongAdder();
adder.increment();
System.out.println(adder.sum());
```

AtomicInteger/AtomicLong support linearizable single-value updates and reads. LongAdder spreads updates across internal cells under contention; useful for metrics and counters with many writers. `sum()` is not an atomic snapshot while updates occur. Do not use LongAdder for enforcing exact quotas or compare-and-set decisions. Atomic classes protect their own operations, not invariants involving multiple values.

## 4.9 Executor Framework — advanced

Executor separates task submission from thread management. ExecutorService adds Future-returning submission and lifecycle. ThreadPoolExecutor parameters:

```java
ExecutorService pool = new ThreadPoolExecutor(
    2, 4, 30, TimeUnit.SECONDS,
    new ArrayBlockingQueue<>(100),
    Executors.defaultThreadFactory(),
    new ThreadPoolExecutor.AbortPolicy());
```

| Parameter | Meaning |
|---|---|
| corePoolSize | core worker count |
| maximumPoolSize | upper worker limit |
| keepAliveTime + unit | idle timeout for extra workers (core timeout optional) |
| workQueue | queues pending tasks |
| threadFactory | names/configures/creates threads |
| handler | action when task rejected |

Typical submission order: create worker below core size → enqueue → grow up to maximum if queue cannot accept → reject. With unbounded queue, maximumPoolSize usually has no effect on growth above core size. With synchronous handoff, workers may grow immediately. Bound queues and choose overload policy deliberately.

| Rejection policy | Behavior |
|---|---|
| AbortPolicy | throws RejectedExecutionException |
| CallerRunsPolicy | runs task in submitting thread if executor is not shut down; backpressure |
| DiscardPolicy | silently drops task |
| DiscardOldestPolicy | drops oldest queued task and retries, unless shut down |

Custom ThreadFactory can name worker threads and install uncaught exception handler; submitted tasks normally capture exceptions in Future rather than invoking that handler. `execute(Runnable)` has no Future; `submit` returns Future and task failure appears via `get()`.

Pool sizing: CPU-bound tasks often use roughly available processors (benchmark); I/O-bound tasks may benefit from more concurrency but respect memory, downstream connection pools and limits. Java 21 virtual-thread-per-task executors suit many blocking I/O tasks, not unlimited downstream requests or faster CPU computation. Avoid unbounded task queues for production services without capacity analysis.

```java
ExecutorService pool = Executors.newFixedThreadPool(2);
try {
    Future<Integer> f = pool.submit(() -> 10+20);
    System.out.println(f.get()); // 30
} finally {
    pool.shutdown(); // no new submissions; queued tasks can finish
    try {
        if (!pool.awaitTermination(5,TimeUnit.SECONDS)) {
            pool.shutdownNow(); // attempts interrupt; returns queued tasks not started
            pool.awaitTermination(5,TimeUnit.SECONDS);
        }
    } catch (InterruptedException e) {
        pool.shutdownNow();
        Thread.currentThread().interrupt();
    }
}
```

`shutdownNow()` is best effort; tasks must cooperate with interruption. For Java 21 ExecutorService also implements AutoCloseable; explicit bounded shutdown gives more control. Future.get blocks; get(timeout,unit) may throw TimeoutException without cancelling task.

## 4.10 CompletableFuture

CompletableFuture supports composition of asynchronous stages. `supplyAsync` returns value, `runAsync` returns Void. Async methods use default async execution facility (commonly ForkJoinPool.commonPool) unless explicit Executor supplied. Non-async continuations may run on completion thread or calling thread; not necessarily a new thread.

```java
CompletableFuture<Integer> a = CompletableFuture.supplyAsync(() -> 10);
CompletableFuture<String> b = a.thenApply(x -> "value="+x);
CompletableFuture<String> c = a.thenCompose(x ->
    CompletableFuture.supplyAsync(() -> "value="+x));
System.out.println(c.join()); // value=10
```

| Method | Use |
|---|---|
| thenApply | transform T → U |
| thenCompose | dependent async T → CompletionStage<U>, flatten |
| thenAccept | consume result, returns Void stage |
| thenRun | action without input/result |
| thenCombine | combine two independently started futures |
| allOf | wait for all, returns CompletableFuture<Void> |
| anyOf | first completed result or failure, returns CompletableFuture<Object> |
| exceptionally | recover from failure only |
| handle | transform success or failure |
| whenComplete | observe success or failure, generally preserves original outcome |

```java
CompletableFuture<Integer> x = CompletableFuture.supplyAsync(() -> 10);
CompletableFuture<Integer> y = CompletableFuture.supplyAsync(() -> 20);
System.out.println(x.thenCombine(y,Integer::sum).join()); // 30
CompletableFuture.allOf(x,y).join();
System.out.println(x.join()+y.join()); // 30
Object first = CompletableFuture.anyOf(x,y).join(); // either result, not guaranteed faster by value
```

allOf completes when all have completed; if any fail, allOf completes exceptionally. It does not collect individual values automatically. anyOf may complete exceptionally if first completion fails. It does not cancel other tasks. thenApply with an async-returning function creates nested future; thenCompose avoids nesting.

```java
CompletableFuture<Integer> f = CompletableFuture.<Integer>supplyAsync(() -> {
    throw new IllegalStateException("failed");
}).exceptionally(ex -> 0);
System.out.println(f.join()); // 0
```

`get()` exposes checked InterruptedException/ExecutionException; `join()` reports exceptional completion via unchecked CompletionException (cancellation may throw CancellationException directly). `orTimeout` completes exceptionally on timeout; `completeOnTimeout` supplies fallback. Neither automatically stops the underlying computation. Use dedicated executor for blocking I/O and explicit timeouts, error recovery and cancellation. Do not block a bounded executor's workers waiting for tasks queued to the same executor.

## 4.11 Concurrent Collections (new chapter)

Ordinary collections are not made thread-safe by declaring their reference volatile. Synchronized wrappers serialize operations using a monitor; concurrent collections permit more concurrency through specialized algorithms. Individual thread-safe operations do not make compound operations automatically atomic.

| Collection | Internal idea | Ordering | Best use |
|---|---|---|---|
| ConcurrentHashMap | concurrent hash table | unspecified | shared key-value state |
| CopyOnWriteArrayList | array copy on writes | list order | many reads, rare writes/listeners |
| ConcurrentLinkedQueue | nonblocking linked queue | FIFO | unbounded concurrent handoff without waiting |
| ArrayBlockingQueue | bounded array, blocking operations | FIFO | bounded producer-consumer |
| LinkedBlockingQueue | linked nodes, optional bounded capacity | FIFO | task buffering |
| PriorityBlockingQueue | heap, unbounded logically | head by priority | priority scheduling |
| SynchronousQueue | direct handoff, no storage | handoff policy | rendezvous, executor handoff |
| ConcurrentSkipListMap | concurrent skip list | sorted | concurrent range queries |

ConcurrentHashMap and ConcurrentSkipListMap reject null keys/values. BlockingQueue implementations reject null; ConcurrentLinkedQueue rejects null. CopyOnWriteArrayList allows null. Ordinary concurrent iterators are often weakly consistent; CopyOnWriteArrayList iterator is snapshot-based and does not reflect later writes or support iterator mutation. ConcurrentHashMap's size under active updates may be transient, not a synchronization signal.

```java
ConcurrentHashMap<String,LongAdder> freq = new ConcurrentHashMap<>();
freq.computeIfAbsent("java",k -> new LongAdder()).increment();
```

Per-key compute/merge operations can be atomic; keep mapping functions short and avoid recursive/conflicting updates. The combination above is good for frequency counters where entries are not concurrently removed and exact instantaneous snapshots are not required.

```java
CopyOnWriteArrayList<String> xs = new CopyOnWriteArrayList<>(List.of("A"));
Iterator<String> it = xs.iterator();
xs.add("B");
while (it.hasNext()) System.out.println(it.next()); // A only
```

Copying each write is O(n) and allocates new backing array; unsuitable for high-write workloads. Snapshot iteration is stable.

### BlockingQueue method families

| Operation | Throws if unavailable | Immediate special value | Blocks | Timed |
|---|---|---|---|---|
| Insert | add(e) | offer(e) → false | put(e) | offer(e,t,unit) |
| Remove | remove() | poll() → null | take() | poll(t,unit) |
| Examine | element() | peek() → null | — | — |

PriorityBlockingQueue is logically unbounded; put generally does not wait for capacity. Its iterator isn't sorted. LinkedBlockingQueue default capacity is Integer.MAX_VALUE, so set a meaningful limit. SynchronousQueue put and take rendezvous without buffering. ConcurrentLinkedQueue poll returns null immediately if empty; no blocking wait. ConcurrentSkipListMap offers expected O(log n) key operations and sorted navigation.

### Synchronized vs concurrent collections

```java
List<Integer> xs = Collections.synchronizedList(new ArrayList<>());
synchronized(xs) { // manual lock for traversal/compound actions
    for (Integer n : xs) System.out.println(n);
}
```

Use synchronized wrapper when simple coarse-grained locking is adequate. Use ConcurrentHashMap for highly concurrent maps, CopyOnWriteArrayList for read-heavy snapshots, BlockingQueue for producer-consumer coordination. Collections.unmodifiableList is not thread safety.

## 4.12 Eight implementation questions (with solutions)

### 1. Thread-safe Singleton (implementation only; pattern trade-offs in LLD)

```java
final class Singleton {
    private static volatile Singleton instance;
    private Singleton() {}
    static Singleton getInstance() {
        Singleton s = instance;
        if (s == null) {
            synchronized(Singleton.class) {
                s = instance;
                if (s == null) instance = s = new Singleton();
            }
        }
        return s;
    }
}
```

Double-checked locking requires volatile for safe publication; inner check prevents second creation after waiting for lock. Simpler alternative: initialization-on-demand holder `private static class Holder { static final Singleton INSTANCE = new Singleton(); }` and return Holder.INSTANCE. Enum singleton also uses class initialization. Singleton scope is per defining classloader, not necessarily entire distributed system.

### 2. Producer-consumer using BlockingQueue

```java
class ProducerConsumer {
    public static void main(String[] args) throws InterruptedException {
        BlockingQueue<Integer> q = new ArrayBlockingQueue<>(3);
        Thread producer = new Thread(() -> {
            try {
                for (int i=1;i<=5;i++) q.put(i);
                q.put(-1); // poison pill, reserved sentinel
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        Thread consumer = new Thread(() -> {
            try {
                int x;
                while ((x=q.take()) != -1) System.out.println(x);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        producer.start(); consumer.start();
        producer.join(); consumer.join();
    }
}
```

Normal uninterrupted output: 1 through 5 in order. This demo has one producer/consumer and a reserved sentinel; real cancellation/failure handling must ensure the peer is also stopped (otherwise it can remain blocked). With multiple consumers use suitable termination signalling for all.

### 3. Two threads print odd and even in sequence

```java
class OddEven {
    private int n=1;
    synchronized void print(int parity) throws InterruptedException {
        while (n<=10) {
            while (n<=10 && n%2!=parity) wait();
            if (n>10) return;
            System.out.println(n++);
            notifyAll();
        }
    }
    public static void main(String[] args) throws InterruptedException {
        OddEven obj = new OddEven();
        Thread odd = new Thread(() -> {
            try { obj.print(1); }
            catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        Thread even = new Thread(() -> {
            try { obj.print(0); }
            catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        odd.start(); even.start(); odd.join(); even.join();
    }
}
```

Output 1..10 under normal execution. Same monitor protects counter; while waits for parity, notifyAll wakes peers after progress. For externally interruptible production use a shared cancellation flag and notifyAll when a worker exits early.

### 4. Three threads print numbers in sequence

```java
class OrderedPrint {
    private int next=1;
    synchronized void print(int id) throws InterruptedException {
        while (next<=12) {
            while (next<=12 && (next-1)%3!=id) wait();
            if (next>12) return;
            System.out.println("T"+id+": "+next++);
            notifyAll();
        }
    }
    public static void main(String[] args) throws InterruptedException {
        OrderedPrint o=new OrderedPrint();
        Thread[] ts=new Thread[3];
        for(int i=0;i<3;i++) {
            int id=i;
            ts[i]=new Thread(() -> {
                try { o.print(id); }
                catch(InterruptedException e) { Thread.currentThread().interrupt(); }
            });
            ts[i].start();
        }
        for(Thread t:ts) t.join();
    }
}
```

T0 prints 1,4,7,10; T1 prints 2,5,8,11; T2 prints 3,6,9,12. Global order is 1..12 in uninterrupted execution. The same cancellation caveat as odd/even applies.

### 5. Thread-safe bank account

```java
class BankAccount {
    private long balance; // smallest currency units, e.g. paise
    BankAccount(long initial) {
        if(initial<0) throw new IllegalArgumentException();
        balance=initial;
    }
    synchronized void deposit(long amount) {
        if(amount<=0) throw new IllegalArgumentException();
        balance=Math.addExact(balance,amount);
    }
    synchronized boolean withdraw(long amount) {
        if(amount<=0) throw new IllegalArgumentException();
        if(balance<amount) return false;
        balance-=amount;
        return true;
    }
    synchronized long getBalance() { return balance; }
}
```

Both deposit and withdraw use same monitor. Check and subtraction are atomic relative to other account operations. Separate locks for both would allow lost updates. For transfers between accounts, also establish global lock ordering or another atomic transaction strategy. This is an in-memory demo, not a durable banking transaction system.

### 6. Deadlock demonstration and prevention

Deadlock requires mutual exclusion, hold-and-wait, no forced preemption and circular wait (Coffman conditions). The following inconsistent order can deadlock (run only as a demonstration, not inside your main suite):

```java
Object a=new Object(), b=new Object();
Thread t1=new Thread(() -> { synchronized(a) { synchronized(b) {} } });
Thread t2=new Thread(() -> { synchronized(b) { synchronized(a) {} } });
// t1.start(); t2.start(); // possible deadlock, scheduling dependent
```

Fix: acquire resources in a consistent global order.

```java
Runnable safe = () -> {
    synchronized(a) {
        synchronized(b) { /* work */ }
    }
};
Thread x=new Thread(safe), y=new Thread(safe);
x.start(); y.start(); x.join(); y.join();
```

Both acquire a then b, removing circular wait for these locks. Other approaches: avoid holding multiple locks, timed tryLock with release/retry, or higher-level concurrency constructs. Use thread dumps to diagnose. Starvation = indefinite lack of access; livelock = active retries without progress; deadlock = threads waiting on each other.

### 7. Thread-safe counter

```java
class SafeCounter {
    private final AtomicInteger n=new AtomicInteger();
    void increment() { n.incrementAndGet(); }
    int get() { return n.get(); }
}
SafeCounter c=new SafeCounter();
Runnable work=()->{ for(int i=0;i<10000;i++) c.increment(); };
Thread a=new Thread(work), b=new Thread(work);
a.start(); b.start(); a.join(); b.join();
System.out.println(c.get()); // 20000
```

Atomic increments prevent lost updates and join ensures both workers complete. Volatile alone would not suffice for ++. A synchronized increment/read pair also works. LongAdder is good for high-contention metrics where exact concurrent snapshots aren't required.

### 8. Asynchronous API calls with CompletableFuture

```java
// Local demonstration functions; replace with real HTTP calls in your project.
ExecutorService io=Executors.newFixedThreadPool(4);
try {
    CompletableFuture<String> user=CompletableFuture.supplyAsync(()->"User: Ravi",io);
    CompletableFuture<Integer> score=CompletableFuture.supplyAsync(()->87,io);
    CompletableFuture<String> report=user.thenCombine(score,
        (u,s)->u+", risk score: "+s)
        .orTimeout(2,TimeUnit.SECONDS)
        .exceptionally(ex->"Report unavailable");
    System.out.println(report.join()); // normally User: Ravi, risk score: 87
} finally { io.shutdown(); }
```

The two independent operations can overlap; combine when both complete. Timeout/failure yields fallback, not automatic cancellation. In a backend application, Java HttpClient.sendAsync returns CompletableFuture and can be composed without wrapping blocking calls. Configure network timeouts, downstream concurrency limits, logging and an appropriate executor lifecycle.

## Rapid interview revision

| Question | Answer |
|---|---|
| Does sleep release a synchronized lock? | No |
| Does wait release all locks? | No, only the monitor waited on |
| Is notify guaranteed FIFO? | No |
| Does volatile make ++ atomic? | No |
| Is synchronized reentrant? | Yes |
| Is CountDownLatch reusable? | No |
| Is CyclicBarrier reusable? | Yes, barring/resetting broken state as appropriate |
| Can LongAdder.sum be a concurrent atomic snapshot? | No |
| Does shutdownNow forcibly stop tasks? | No |
| thenApply vs thenCompose? | Map vs flatten async dependent stage |
| Does allOf return results? | No, Void; collect individual results |
| Can ConcurrentHashMap contain null? | No |
| CopyOnWriteArrayList iterator? | Snapshot |
| Can a Thread restart after termination? | No |

## References
- [JLS: threads and locks / memory model](https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html)
- [java.util.concurrent overview](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)
- [ConcurrentHashMap](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html)
- [CompletableFuture](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html)
- [ThreadPoolExecutor](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)
- [Thread](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Thread.html)
