# Task 1 — Local/remote boundary observations

The shared PostgreSQL server task was not executed in this environment. The
local SQLite two-writer fallback was run with
[concurrency.py](./concurrency.py).

Observed result:

```text
writer B: database is locked
parts_produced: 2
```

Writer A held `BEGIN IMMEDIATE`; writer B could not update until A committed.
After the commit, B's update succeeded. This demonstrates local write
contention and serialized changes.

Three observations:

1. Embedded SQLite is easier to deploy locally because the application does
   not need a separate database server or a network connection.
2. Concurrent writers contend for a file-level database write lock.
3. A network or server outage can make all remote clients fail at once; this
   operational failure mode was described in the module scenario, not
   reproduced here.

ACID describes transaction guarantees. BASE describes a style of distributed
availability and eventual convergence. CAP concerns the consistency vs.
availability choice during a network partition; it is not a permanent
three-choice menu.
