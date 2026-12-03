# Module 6b — Polyglot Persistence & the Decision

[← Previous: Module 6a](../Module06a/README.md) |
[Quick module index](./00-index.md) |
[Reflection 6b](../Reflections/ref06b.md)

> **One line:** choose where each Kortmann workload belongs, then defend the
> choice with measurements and observed trade-offs.

Module 6a moved the two-million-row report to Parquet and DuckDB. This module
tests the remaining boundary: remote shared databases, flexible vendor
metadata, key-value session lookups, and one explicit storage decision.

## Learning goals

By the end of this module, I can:

1. Store and query semi-structured JSON in SQLite, and verify when an
   expression index is used.
2. Compare key-value access using `shelve` and SQLite.
3. Explain ACID, BASE, and CAP using observed local concurrency and remote
   database trade-offs.
4. Choose storage per workload and defend the decision with measurements.
5. Explain what changes when the same data is hosted on a shared server.

## Contents

- [Task 1 — Local vs. remote boundary](#task-1--local-vs-remote-boundary)
- [Task 2 — JSON and key-value shapes](#task-2--json-and-key-value-shapes)
- [Task 3 — Decision record and defence](#task-3--decision-record-and-defence)
- [Homework — Key-value benchmark](#homework--key-value-benchmark)
- [Project ticket](#project-ticket)
- [Theory appendix](#theory-appendix)

## Task 1 — Local vs. remote boundary

The class PostgreSQL server was not available in this environment, so this
portfolio records the specified SQLite two-writer fallback instead. Run:

```powershell
uv run python Module06b\concurrency.py
```

The script opens two connections to one SQLite file. Connection A holds a
write reservation; connection B attempts a competing write and receives the
SQLite lock error. It then releases the transaction and verifies the accepted
write. See [task-1-observations.md](./task-1-observations.md).

The three observations are:

1. **Easier:** embedded SQLite avoids a separate server, network endpoint,
   credentials, and server operations.
2. **Harder:** simultaneous writers contend for the same database-file write
   lock; remote access also depends on network and server availability.
3. **Failure added by a server:** loss of the server or network makes every
   remote client unavailable even if their application processes remain
   running.

These are not a live PostgreSQL test. The network/server outage is an
operational implication from the scenario, not an outage reproduced here.

### ACID, BASE, and CAP

- **ACID:** atomicity, consistency, isolation, durability for transactions.
- **BASE:** basically available, soft state, eventually consistent; commonly
  used to describe distributed systems that accept temporary divergence.
- **CAP:** during a network partition, a distributed system must favor
  consistency or availability for the affected operation. SQLite avoids
  distributed partition behavior by remaining local.

## Task 2 — JSON and key-value shapes

Run the JSON experiment:

```powershell
uv run python Module06b\json_bench.py
```

It creates `polyglot.db` locally, verifies valid JSON, queries scalar paths
and `json_each`, and compares the expression-index plan with a deliberately
different expression. The JSON-index measurement is in
[json-results.txt](./json-results.txt).

The index is on exactly:

```sql
json_extract(meta, '$.vendor')
```

The matching query uses the index. The `->>` spelling is a different
expression, so it scans instead. JSON avoids a table migration for each new
vendor field but does not provide typed relational columns or effortless
joins.

For session state, `shelve` is a key-value store while SQLite is the local
relational database. Run:

```powershell
uv run python Module06b\kv_compare.py
```

Recorded results and the workload choice are in
[kv-results.md](./kv-results.md). On this Windows run, `shelve` wrote its
20,000 key-value pairs in 18.506 s and read them in 0.482 s; SQLite
`executemany` wrote them in 0.079 s and the individual lookup loop took
4.115 s. These are local results, not portable performance guarantees.
Generated store files are ignored by Git.

## Task 3 — Decision record and defence

The complete workload table, accepted costs, stale-data effects, and
single-engine answer are in [decision-record.md](./decision-record.md).
Written defence prompts and current responses are included there; no live
pod-to-pod defence is claimed.

## Homework — Key-value benchmark

The key-value benchmark has been run locally. Replace the recorded numbers if
re-running on another platform because `shelve` uses a platform-dependent
backend. Report the order of magnitude and compare the same 20,000 set/get
operations.

## Project ticket

[project-ticket.md](./project-ticket.md) contains a candidate problem and a
fill-in template. Confirm the named stakeholder and source with the actual
project team before treating the candidate as the final project brief.

## Portfolio evidence

- [ ] [JSON benchmark](./json_bench.py), [output](./json-results.txt), and
  both query plans
- [ ] [Concurrency fallback](./concurrency.py) and
  [observations](./task-1-observations.md)
- [ ] [Decision record](./decision-record.md) and defence responses
- [ ] [Key-value comparison](./kv_compare.py) and [results](./kv-results.md)
- [ ] [Project ticket](./project-ticket.md)
- [ ] [Reflection 6b](../Reflections/ref06b.md)

## Theory appendix

### Schemaless is not schema-free

A JSON column constrained with `json_valid`, indexed on the paths actually
queried, and documented for consumers still has a schema. The structure is
more flexible, but the application takes on more validation responsibility.
The exact indexed expression matters: logically equivalent expressions need
not use the same expression index.

### Local vs. remote

A server adds concurrent client connections, network latency, credentials,
and server operations. It can provide centralized concurrent access, but
network or server failure affects all remote clients. The choice should follow
the measured workload and availability requirement, not a blanket rule that
one database style is always superior.

### Further reading

- [SQLite JSON functions](https://www.sqlite.org/json1.html)
- [SQLite expression indexes](https://www.sqlite.org/expridx.html)
- [DuckDB: Why DuckDB](https://duckdb.org/why_duckdb.html)
- [Local-first software](https://www.inkandswitch.com/essay/local-first/)
- [Nushell](https://www.nushell.sh/)

## Summary

Module 6b compares JSON, key-value, and relational storage, then uses workload evidence to defend a local-versus-server database decision.
