# Module 6b — Polyglot Persistence & the Decision

[← Previous: Module 6a](../Module06a/README.md) |
[Quick module index](./00-index.md) |
[Reflection 6b](../Reflections/ref06b.md)

> **One line:** choose where each Kortmann workload belongs, then defend the
> choice with measurements and observed trade-offs.

Module 6a moved the two-million-row report to Parquet and DuckDB. This module
tests the remaining boundary: shared-server access, flexible vendor metadata,
key-value session lookups, and one explicit storage decision.

## Learning goals

By the end of this module, I can:

1. Store and query semi-structured JSON in SQLite using `json_extract`,
   `json_each`, and an expression index.
2. Implement and evaluate a key-value access pattern against SQLite.
3. Explain ACID, BASE, and CAP using observed local concurrency and remote
   database trade-offs.
4. Choose storage per workload and defend the choice with measurements.
5. Explain what changes, and what gets harder, when the same data is hosted
   on a server.

## Table of contents

- [The challenge](#the-challenge)
- [Task 1 — Test the local/server boundary](#task-1--test-the-localserver-boundary)
- [Task 2 — Compare JSON and key-value shapes](#task-2--compare-json-and-key-value-shapes)
- [Task 3 — Make and defend the decision](#task-3--make-and-defend-the-decision)
- [Homework — Run the key-value benchmark](#homework--run-the-key-value-benchmark)
- [Project ticket](#project-ticket)
- [Reflection](#reflection)
- [Theory appendix](#theory-appendix)
- [Portfolio evidence](#portfolio-evidence)
- [Back to portfolio overview](../README.md)
- [Summary](#summary)

## The challenge

Kortmann has four core workloads:

| Workload | Main requirement |
|---|---|
| Append-only machine/job ingest | Durable writes every 30 seconds, including during network loss |
| Two-year month-end reporting | Fast analytical scans without blocking the operational writer |
| Evolving vendor metadata | Accept new fields without a relational migration for every vendor change |
| Dashboard session lookups | Retrieve short-lived state by one key |

One engine can serve all four, but with different costs. The tasks below
measure or observe those costs and use them in the decision record.

Run the local evidence scripts from the repository root:

```powershell
uv run python Module06b\concurrency.py
uv run python Module06b\json_bench.py
uv run python Module06b\kv_compare.py
```

Generated database and session files are ignored by Git.

## Task 1 — Test the local/server boundary

### Requested experiment and environment limitation

The class exercise uses a shared PostgreSQL server: connect through pgweb,
read and insert a `machine` row, update the same row from two clients, then
observe the instructor stop and restart the database process. That shared
server, class credentials, and instructor-controlled outage were unavailable
in this environment, so no remote PostgreSQL result is claimed.

Instead, `concurrency.py` runs the specified SQLite fallback. Writer A opens
`BEGIN IMMEDIATE` and updates one row. Writer B's competing update fails with
`database is locked`; after A commits, B succeeds. The final counter is 2.
Captured output: [task-1-results.txt](./task-1-results.txt). Observations:
[task-1-observations.md](./task-1-observations.md).

### Three observations

1. **Easier:** embedded SQLite runs locally without a separate server,
   network endpoint, database credentials, or server operations.
2. **Harder:** simultaneous writers contend for SQLite's write lock; a
   shared server adds network latency, credentials, deployment, monitoring,
   and availability dependencies.
3. **New server failure mode:** if the database process or network becomes
   unavailable, remote clients can all lose database access at once even
   while their application processes continue running. This was described by
   the exercise, not reproduced here.

### ACID, BASE, and CAP answer

- **ACID** describes transaction guarantees: atomicity, consistency,
  isolation, and durability.
- **BASE** describes a distributed-system approach that favors availability
  and accepts soft state and eventual consistency.
- **CAP** describes the consistency-versus-availability choice during a
  network partition. A partition is a condition to tolerate, not a third
  option that can be avoided by choosing a database.
- SQLite is ACID for local transactions; it avoids distributed partition
  behavior by keeping the database local. A shared server enables coordinated
  clients but adds network and server failure modes.

## Task 2 — Compare JSON and key-value shapes

### Vendor metadata as JSON

`json_bench.py` creates 1,000 device rows with a JSON `meta` field constrained
by `CHECK(json_valid(meta))`. It demonstrates scalar extraction with
`json_extract`, iterates fields with `json_each`, and checks that malformed
JSON is rejected.

The expression index is:

```sql
CREATE INDEX ix_device_vendor
ON device(json_extract(meta, '$.vendor'));
```

The tested query using the identical `json_extract(meta, '$.vendor')`
expression returns 334 Fanuc rows and reports `SEARCH device USING INDEX
ix_device_vendor`. The alternative `meta ->> '$.vendor'` returns the same
334 rows but reports `SCAN device`. SQLite expression indexes are matched
against the query expression; an equivalent-looking spelling is not
guaranteed to use the index. The index plans and JSON checks are recorded in
[json-results.txt](./json-results.txt).

**Decision:** keep vendor metadata as JSON beside the relational device row.
It can evolve without adding a column for each new vendor field, while the
device still joins directly to relational machine/site data. Accept weaker
column-level typing, explicit path validation, and expression-specific
indexing.

### Dashboard session state as key-value data

`kv_compare.py` compares 20,000 sets and 20,000 gets using Python `shelve`
and SQLite. Latest run on this Windows environment:

| Store | 20,000 sets | 20,000 gets |
|---|---:|---:|
| `shelve` | 15.995 s | 0.203 s |
| SQLite (`executemany` set, individual lookup loop) | 0.055 s | 1.303 s |

These are platform- and implementation-dependent timings, not a universal
ranking. SQLite's batch write was roughly two orders of magnitude faster in
this run; `shelve`'s direct get loop was several times faster. SQLite can run
relational queries across sessions, enforce constraints, and transact
updates; `shelve` provides direct key/value access without that SQL query
interface.

**Decision:** use `shelve` only for disposable, single-process state where
direct lookups are all that is needed. Use SQLite if session state needs
durability, transactions, concurrent access, constraints, or queries across
sessions. Full results and the trade-off are in
[kv-results.md](./kv-results.md).

## Task 3 — Make and defend the decision

The table applies the evidence from Modules 1, 4, 6a, and 6b. Detailed
accepted costs, freshness effects, and defence answers are in the
[decision record](./decision-record.md).

| Workload | Engine | Evidence and reason | Cost accepted / what breaks |
|---|---|---|---|
| Two-year month-end report | Parquet + DuckDB | Module 6a: dashboard median 2,946.5 ms in SQLite vs 31.1 ms in DuckDB (94.9×); monthly 2,386.0 vs 83.0 ms (28.7×). Refreshed Parquet is 1,439,663 bytes. | Nightly refresh and a labelled delay. If stale, the report shows the last complete snapshot; rebuild and publish a verified copy. |
| Machine/job ingest every 30 seconds; committed data must survive a crash | SQLite | Module 4 replayed the same three input keys twice and retained three rows; constraints and UPSERT support durable, idempotent local writes. | Single-writer contention, local backup responsibility, and bounded local storage. An uncommitted transaction may be lost; committed data still needs reliable storage and backups. |
| Evolving vendor metadata | SQLite JSON | Module 6b: 1,000 rows; `json_valid` rejects malformed data; the matching vendor expression uses the index while the alternate spelling scans. | JSON paths need validation and matching expressions; values have less column-level typing. Missing or invalid metadata affects vendor-specific screens. |
| Dashboard session state by key | `shelve` for disposable, single-process cache; SQLite when durable/queryable | Latest 20,000-operation run: `shelve` set/get 15.995/0.203 s; SQLite 0.055/1.303 s. | `shelve` is local and backend-dependent. A lost cache resets session preferences; do not make it the source of truth. SQLite costs more for individual Python lookup loops but supports SQL and transactions. |
| Concurrent network users (optional) | PostgreSQL server when centralized access is required | No live class server run; local fallback showed writer B blocked by the SQLite write lock until writer A committed. | Network/server uptime, credentials, and operations. A server outage interrupts remote clients. |

### Defence and one-engine answer

**If Kortmann could run only one engine, choose SQLite.** It is the
transactional source of truth for the continuous machine ingest and can keep
working at the edge without a network. The first compromise is month-end
report latency: the measured SQLite aggregates are far slower than DuckDB
over Parquet and compete with operational data access. If reporting or
centralized concurrent access becomes a measured requirement, add a
derived DuckDB/Parquet layer or a PostgreSQL server rather than forcing one
engine to serve every access pattern.

Written defence answers:

- **Which row has no live measurement?** The PostgreSQL/shared-server row;
  only the local SQLite fallback was run.
- **Where is data duplicated, and who updates it?** The Parquet report is a
  derived copy; a scheduled refresh owner regenerates, verifies, and
  publishes it. Vendor JSON remains on the relational device record.
- **What breaks if two people write at once?** SQLite serializes writes; a
  competing write can wait or fail with `database is locked`. Keep
  transactions short and add a server only if concurrency needs justify it.
- **Why a database rather than spreadsheets?** Constraints, unique keys,
  foreign keys, transactions, parameterized queries, and reproducible SQL
  make updates safer and repeatable.

No live pod-to-pod defence or peer-driven row change took place in this
environment. The written answers are individual preparation, not a claim
that a group discussion occurred. See the [decision record](./decision-record.md).

## Homework — Run the key-value benchmark

The benchmark was run locally rather than left as future homework. Latest
four measurements are included above and in [kv-results.md](./kv-results.md).
The result supports a conditional choice: `shelve` can suit a disposable
single-key cache, while SQLite is the stronger fit when session information
must be durable, transactional, or queried across users.

On platforms where `shelve` creates sidecar files, `Module06b/sessions*` is
ignored in [.gitignore](../.gitignore).

## Project ticket

**Candidate:** A maintenance planner responsible for machine availability
needs to identify machines with repeated maintenance incidents so they can
prioritize preventive work and spare-part readiness. The first query should
group maintenance jobs and parts by machine and month, then flag machines
above a threshold agreed with the team. The Module 5 maintenance schema is a
reproducible starting source; the project team should confirm that it fits
the final use case or generate additional history with a seeded script and
document its assumptions. The complete candidate and fill-in template are in
[project-ticket.md](./project-ticket.md).

## Reflection

The main lesson is that "schemaless" still requires design: JSON fields need
validation and stable indexed paths, and session state needs an explicit
durability and queryability choice. The JSON plan comparison and two-writer
fallback made planner and concurrency behavior directly observable. The
shared PostgreSQL server and live peer defence were unavailable, so those
observations are clearly separated from what was actually tested. The full
reflection is in [ref06b.md](../Reflections/ref06b.md).

## Theory appendix

### ACID, BASE, and CAP

**ACID** means atomicity (all or nothing), consistency (constraints hold),
isolation (transactions do not see partial work), and durability (committed
work survives a crash, subject to reliable storage). **BASE** means
basically available, soft state, and eventually consistent; replicas may
temporarily disagree while converging. **CAP** applies during a network
partition: a distributed system must favor consistency or availability for
the affected operation. It is not a permanent "pick any two" menu.

### Schemaless is not schema-free

A JSON column with a `json_valid` constraint, indexed paths, and documented
keys still has a schema. The structure is more flexible, but the application
must validate fields and maintain stable query paths. The index on
`json_extract(meta, '$.vendor')` does not automatically cover a different
expression.

The historical XML database movement made a similar promise: preserve
evolving documents and query their structure. It suited document-centered
publishing, archives, and catalogues, but using XML as a universal data model
added complexity where relational structures or simpler API formats worked
better. The lasting lesson is not that XML is bad; it is that the format
alone does not define or enforce an application's schema.

### Local versus remote

A server can provide centralized concurrent access, but adds network
latency, credentials, operations, and a failure dependency shared by
clients. SQLite avoids that remote dependency but has local writer
contention. The right choice depends on availability and concurrency needs,
not a blanket preference for embedded or server databases.

### Further reading

- [SQLite JSON functions](https://www.sqlite.org/json1.html)
- [SQLite expression indexes](https://www.sqlite.org/expridx.html)
- [DuckDB: Why DuckDB](https://duckdb.org/why_duckdb.html)
- [Local-first software](https://www.inkandswitch.com/essay/local-first/)
- [Nushell](https://www.nushell.sh/)

## Portfolio evidence

- [Task 1 observations](./task-1-observations.md) and
  [captured concurrency output](./task-1-results.txt)
- [JSON benchmark](./json_bench.py) and [query-plan evidence](./json-results.txt)
- [Key-value benchmark](./kv_compare.py) and [measured results](./kv-results.md)
- [Decision record and defence responses](./decision-record.md)
- [Project ticket](./project-ticket.md)
- [Reflection 6b](../Reflections/ref06b.md)
- [Back to portfolio overview](../README.md)

## Summary

Module 6b uses concurrency, JSON-index, and key-value experiments to choose
storage per workload. SQLite remains the source of truth, DuckDB/Parquet
serves analytics, JSON holds evolving metadata, and a key-value cache is
appropriate only when its durability and query limitations are acceptable.
