---
share: true
---

> [!note] Added · Fresher review 2026
> [[00 Study topic orders|Learning path]] · [[Fresher SDE coverage review - 2026-12-30|Review]]

## Use the right reference
[[02 OS_Full_Notes.pdf#page=9|System calls]] → [[02 OS_Full_Notes.pdf#page=14|processes]] → [[02 OS_Full_Notes.pdf#page=18|scheduling]] → [[02 OS_Full_Notes.pdf#page=21|synchronization]] → [[02 OS_Full_Notes.pdf#page=26|deadlock]] → [[02 OS_Full_Notes.pdf#page=31|memory]] → [[02 OS_Full_Notes.pdf#page=38|faults]]. Finish with [[03 Complete OPERATING SYSTEMS.pdf#page=13|files, I/O and disks, pp. 13–15]].

### Why did a request stall?
Threads in a process share address space and file descriptors, with individual registers and stacks. Processes can map shared pages explicitly. A system call enters kernel mode and may return on the same thread. A blocking read can instead cause a context switch. A pipe carries bytes between endpoints, shared memory avoids repeated copying but needs synchronization, and sockets cross machine boundaries.

### Scheduling by hand
A arrives at 0 with CPU burst 5, B at 1 with burst 2. Ignore switching overhead. FCFS runs A 0–5, B 5–7. Turnaround = finish − arrival, so 5 and 6. Waiting = turnaround − CPU for this CPU-only case, so 0 and 4. Round robin with quantum 2 runs A 0–2, B 2–4, A 4–7. Waits become 2 and 1. B’s first-response delay falls from 4 to 1. Smaller quanta add overhead. Priority aging can mitigate starvation.

### Two transfers lock accounts in opposite orders
A holds 1 waiting for 2. B holds 2 waiting for 1. Mutual exclusion, hold-and-wait, no forced preemption and circular wait coexist. Acquire in ascending account ID to break cycles. A cycle suffices for single-instance resources. Multiple instances require checking remaining allocations and requests. A retry loop can livelock while both threads keep acting. A semaphore with three permits limits concurrent work, a mutex protects ownership of one critical section.

### Translation and eviction
With 4 KiB pages, address 0x2345 splits into page 2 and offset 0x345. Frame 7 gives 0x7345. A TLB miss can resolve through a resident page table entry. A fault can trigger demand-zero, copy-on-write, a file read or an access error. Dirty eviction may require writeback. Fixed pages waste space inside the last page. Variable contiguous allocation can leave scattered free holes.
With three empty frames trace 1,2,3,1,4,1. FIFO evicts 1 then 2 (five faults). LRU evicts 2 and hits 1 (four). Under memory pressure repeated page-ins can dominate execution. Measure faults and working set before adding threads.

### Files and I/O
A directory maps a name to file metadata. A descriptor references an open file description. On Unix, unlink can remove the name while an open descriptor remains usable. A successful buffered write can still be in cache. Durability may require syncing file and directory according to the filesystem. Journaling aids recovery, separate backups cover loss. Disk scheduling can reduce HDD seeks. SSDs have different costs. Explain how interrupts and DMA let the CPU avoid polling every transferred byte.

