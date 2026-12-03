# Module 6a — Moving the Analytical Workload

## Study goals

By the end of this module, I can:

1. Export a SQLite report table to a reproducible Parquet file.
2. Compare equivalent SQLite and DuckDB aggregate queries using interleaved
   runs and the median.
3. Explain a DuckDB `EXPLAIN ANALYZE` plan, including its row counts and
   dominating operator.
4. Measure point writes and lookups to identify when DuckDB is the wrong
   engine.
5. Decide what remains in SQLite, what moves to a Parquet analytical copy,
   and how that copy remains fresh.

## Table of contents

- [Dataset setup](#dataset-setup)
- [Task 1 — Build the history](#task-1--build-the-history)
- [Task 2 — Convert to Parquet](#task-2--convert-to-parquet)
- [Task 3 — Race SQLite and DuckDB](#task-3--race-sqlite-and-duckdb)
- [Task 4 — Read the query plans](#task-4--read-the-query-plans)
- [Task 5 — Find the engine boundary](#task-5--find-the-engine-boundary)
- [Task 6 — Decide and document](#task-6--decide-and-document)
- [Portfolio evidence](#portfolio-evidence)
- [Measured results](#measured-results)

## Dataset setup

Module 6a uses the [Module 5](../Module05/Read.MD) `report_jobpart` table as
its source of truth. `prepare.py` copies that 200,000-row report across ten
91-day periods to create a reproducible 2,000,000-row history in
`history.db`.

Run the module from the repository root:

```powershell
uv run python Module06a\prepare.py
uv run python Module06a\to_parquet.py
uv run python Module06a\race.py
uv run python Module06a\plan.py
uv run python Module06a\boundary.py
uv run python Module06a\refresh.py --check
```

Generated databases and Parquet files are evidence outputs and are not
committed to source control.

## Task 1 — Build the history

`prepare.py` creates `history.db` and a source CSV. The script uses a
recursive 91-day expansion over the original report table.

The generated history contains 2,000,000 rows. It is about 2.5 years of
repeated report history, which is sufficient for the comparative workload.

## Task 2 — Convert to Parquet

`to_parquet.py` expands the source CSV with DuckDB and writes
`report_history.parquet`. It also checks the row count and sum in both
engines; an equivalence failure means the data is not ready for benchmarking.

The Parquet file is immutable in this workflow: refreshes replace the
completed file rather than updating rows in place.

## Task 3 — Race SQLite and DuckDB

`race.py` runs the dashboard and monthly queries five times, alternating
SQLite and DuckDB and reporting the median with the min-max spread.

The timing table and exact runs are recorded in
[`duckdb-notes.md`](./duckdb-notes.md).

## Task 4 — Read the query plans

`plan.py` captures DuckDB `EXPLAIN ANALYZE` for the dashboard aggregate.
The plan identifies the `READ_PARQUET` table scan and the `HASH_GROUP_BY`
operator. `EXPLAIN ANALYZE` is a measured plan because it executes the
query; SQLite `EXPLAIN QUERY PLAN` is a prediction of access strategy.

## Task 5 — Find the engine boundary

`boundary.py` measures 1,000 individual inserts and lookups in SQLite and
DuckDB. It also reports the `executemany` insert variant. The boundary script
shows where per-statement OLTP work belongs in SQLite and bulk analytical
work belongs in DuckDB.

## Task 6 — Decide and document

The short operations recommendation is in
[`recommendation.md`](./recommendation.md). It identifies the moving
analytical workload, the systems that remain in SQLite, refresh ownership,
and stale-data detection.

## Measured results

The five-run interleaved benchmark measured 4033.0 ms in SQLite and 27.6 ms
in DuckDB for the dashboard aggregate: 146.0 times faster in this run.
The monthly aggregate measured 3189.1 ms in SQLite and 84.8 ms in DuckDB:
37.6 times faster. DuckDB processed 2,000,000 scan rows and produced 350
groups from `machine_id`, `site`, `technician`, and `part_price`.

The boundary benchmark measured 1.9 ms for 1,000 SQLite inserts versus
1582.7 ms for DuckDB, and 2.5 ms for SQLite lookups versus 996.6 ms for
DuckDB. Details and refresh outputs are in
[`duckdb-notes.md`](./duckdb-notes.md).

## Portfolio evidence

- [ ] `prepare.py`, `to_parquet.py`, and matched row-count and sum checks
- [ ] Parquet and SQLite file sizes
- [ ] `race.py` and median timing table
- [ ] `plan.py` output with the dominating operator marked
- [ ] `boundary.py` insert and lookup measurements
- [ ] [Operations recommendation](./recommendation.md)
- [ ] [DuckDB notes](./duckdb-notes.md)
- [ ] [Reflection](../Reflections/ref06.md)
- [ ] [Next: Module 6b — Polyglot Persistence](../Module06b/README.md)

## Summary

Module 6a compares SQLite and DuckDB for analytical work and uses measurements to decide where each workload belongs.
