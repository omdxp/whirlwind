<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# core.jobs

A job system: worker threads, each with a queue of its own, that run
closures handed to them. A worker takes from the back of its own queue
and, with that empty, steals from the front of another's, so work
spreads to whichever threads are free. A job is counted on a
`JobCounter`, and a thread waiting on one runs jobs itself until it
reaches zero, so waiting never sits idle or deadlocks.

## JobCounter

```fun
pub compound JobCounter {
  Atomic<num> left;
}
```

Jobs not yet finished; `JobSystem.wait` returns once it reaches zero.

## job_counter

```fun
pub fun job_counter() JobCounter
```

## JobSystem

```fun
pub compound JobSystem {
  // Queues, one per worker thread and one for the threads outside them
  // (index 0) that submit and wait.
  num                   queue_count;
  WorkerQueue*          queues;
  Vec<RuntimeAsyncTask> threads;
  // Where outside submissions go next, round robin.
  Atomic<num>           next;
  // Jobs queued and not yet taken, and the sleep of workers with none.
  Atomic<num>           queued;
  Mutex                 sleep_lock;
  CondVar               wake;
  Atomic<num>           stopping;
}
```

### JobSystem.submit

```fun
pub submit(closure() void run, JobCounter* counter)
```

Queues `run`, counted on `counter`. The system owns `run` from here
and frees what it captured once it has run.

### JobSystem.wait

```fun
pub wait(JobCounter* counter)
```

Runs jobs until every one counted on `counter` has finished.

### JobSystem.parallel_for

```fun
pub parallel_for(num count, num grain, closure(num, num) void body)
```

Calls `body(start, end)` over `0` to `count` in slices of at most
`grain`, spread across the workers, and returns once all are done.

### JobSystem.threads_count

```fun
pub threads_count() num
```

How many threads run jobs, counting the one that waits.

### JobSystem.free

```fun
pub free()
```

Stops the workers, once they finish what they're running, and frees
everything. Jobs still queued are dropped.

## job_system_new

```fun
pub fun job_system_new(num workers) JobSystem*
```

A job system with `workers` threads besides the ones that use it; with
0 workers every job runs on whichever thread waits for it.
