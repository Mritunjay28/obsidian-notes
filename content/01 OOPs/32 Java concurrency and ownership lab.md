---
share: true
---

> [!note] Added · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Before concurrency
Explain identity, value equality and ownership with a booking DTO. A final list reference can still point at mutable data. List.copyOf snapshots the list structure but mutable elements still alias. Use immutable elements or deep copy them. A record has the same issue. A class implementing value equality must implement consistent hashCode. Keep fields used for identity stable.

Try-with-resources closes in reverse declaration order. If the body and close both throw, inspect suppressed exceptions. Use explicit UTF-8 for text. Stream intermediate operations are lazy and a terminal operation may skip redundant work. Do not rely on peek for required side effects.

## Run the race-free version
Save as Seats.java with a JDK supporting records or newer. Run `java Seats.java`. Both workers race after a shared start signal. The winner is unspecified, the number of winners is fixed.

```java
import java.util.concurrent.*;

public class Seats {
    private int left = 1;
    synchronized boolean reserve() {
        if (left == 0) return false;
        left--;
        return true;
    }

    public static void main(String[] args) throws Exception {
        Seats seats = new Seats();
        ExecutorService pool = Executors.newFixedThreadPool(2);
        CountDownLatch start = new CountDownLatch(1);
        Callable<Boolean> attempt = () -> {
            start.await();
            return seats.reserve();
        };
        try {
            Future<Boolean> a = pool.submit(attempt);
            Future<Boolean> b = pool.submit(attempt);
            start.countDown();
            int wins = (a.get() ? 1 : 0) + (b.get() ? 1 : 0);
            if (wins != 1 || seats.left != 0) throw new AssertionError();
            System.out.println("one reservation");
        } finally {
            pool.shutdownNow();
        }
    }
}
```

The same monitor guards the check and decrement. Unlock happens-before the next acquisition and Future.get publishes completion effects. Volatile alone permits both callers to read 1. Synchronizing two independent Seats instances fails across servers. Move the invariant to [[02 DBMS/01 DBMS/00 Database practice and learning order|Database practice and learning order]].

## Diagnose a stuck service
- BLOCKED means monitor entry or reentry. WAITING can mean join, wait or park. RUNNABLE includes execution and some OS waits. Inspect the stack alongside state. sleep retains locks. wait releases only the monitor being waited on.
- For a full pool whose tasks submit children to the same pool then block on them, look for starvation. Compose stages with thenCompose for dependent asynchronous work, thenCombine for independent results. Use a suitable executor for blocking calls, limit queue size and define rejection behavior. A timeout alone may leave work running.
- Propagate InterruptedException where possible. If caught and unable to propagate, restore the flag with Thread.currentThread().interrupt() and exit cleanly. Do not swallow cancellation.
- Compare retained heap after collection with allocation rate. A static listener collection can retain obsolete objects. Deep recursion consumes stack. Closing a file promptly needs explicit resource management.
- Interview check: draw the order of monitor acquisitions and future completions. Explain why a single green run cannot prove the absence of races.

