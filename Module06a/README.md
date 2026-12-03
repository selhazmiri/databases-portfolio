# Module 6a — The Analytical Engine (DuckDB)

## Learning goals

By the end of this module, I can:

1. Build a repeatable analytical history from an existing SQLite reporting
   table.
2. Export data to Parquet and verify that the export preserves row counts and
   aggregate values.
3. Compare equivalent SQLite and DuckDB queries using repeated, interleaved
   measurements.
4. Read query plans and distinguish measured execution plans from planned
   access strategies.
5. Measure point-write and lookup workloads to identify the OLTP/OLAP engine
   boundary.
6. Design a refresh, validation, and ownership process for an analytical copy.

## Table of contents

- [Setup and reproducibility](#setup-and-reproducibility)
- [Task 1 — Build the history](#task-1--build-the-history)
- [Task 2 — Convert to Parquet](#task-2--convert-to-parquet)
- [Task 3 — Benchmark SQLite and DuckDB](#task-3--benchmark-sqlite-and-duckdb)
- [Task 4 — Inspect the query plans](#task-4--inspect-the-query-plans)
- [Task 5 — Measure the engine boundary](#task-5--measure-the-engine-boundary)
- [Task 6 — Make and document the recommendation](#task-6--make-and-document-the-recommendation)
- [Task 7 — Refresh and verify the analytical copy](#task-7--refresh-and-verify-the-analytical-copy)
- [Optional stretchers](#optional-stretchers)
- [Portfolio evidence](#portfolio-evidence)
- [Summary](#summary)

## Setup and reproducibility

Module 6a uses Module 5's `report_jobpart` as its source. First build the
Module 5 source database as described in the
[Module 5 README](../Module05/Read.MD), then run these commands from the
repository root:

```powershell
uv run python Module06a\prepare.py
uv run python Module06a\to_parquet.py
uv run python Module06a\race.py
$env:PYTHONIOENCODING = "utf-8"
uv run python Module06a\plan.py
uv run python Module06a\boundary.py
uv run python Module06a\refresh.py --check
```

`prepare.py` creates a reproducible 2,000,000-row `history.db` by expanding
the 200,000-row source across ten 91-day offsets. The generated database, CSV,
and Parquet files are build outputs and are ignored by Git.

## Task 1 — Build the history

`prepare.py` expands each row from the Module 5 report into ten dated
historical rows and creates `report_jobpart.csv` from the source report.
The history contains 2,000,000 rows. `history.db` is the SQLite comparison
dataset and the source for the verified refresh.

## Task 2 — Convert to Parquet

`to_parquet.py` expands the CSV through DuckDB and writes the initial
analytical Parquet file. It checks row count and `SUM(part_price)` against
SQLite before allowing the result to be used.

| Validation or file | Result |
|---|---:|
| SQLite rows | 2,000,000 |
| Parquet rows | 2,000,000 |
| SQLite `SUM(part_price)` | 21,000,000.00 |
| Parquet `SUM(part_price)` | 21,000,000.00 |
| SQLite database size | 112,685,056 bytes |
| Initial Parquet size | 2,325,330 bytes |
| Zstandard refreshed Parquet size | 1,439,663 bytes |

The initial Parquet file is about 48.5 times smaller than SQLite; the final
Zstandard file is about 78.3 times smaller. Parquet is a columnar analytical
copy, not a replacement for the normalized transactional source.

## Task 3 — Benchmark SQLite and DuckDB

`race.py` warms both engines and runs five timed executions for each query,
alternating SQLite and DuckDB. The table gives medians and observed
min-to-max ranges from this machine; these are measurements, not universal
performance guarantees.

| Query | SQLite median (range) | DuckDB median (range) | DuckDB speedup |
|---|---:|---:|---:|
| Dashboard aggregate | 2,946.5 ms (2,930.5–3,308.4) | 31.1 ms (28.5–32.4) | 94.9× |
| Monthly aggregate | 2,386.0 ms (2,345.5–2,408.5) | 83.0 ms (80.3–86.3) | 28.7× |

DuckDB is substantially faster for these scans and grouped aggregates on the
Parquet copy. The exact output is saved in
[race-results.txt](./race-results.txt).

## Task 4 — Inspect the query plans

`plan.py` runs DuckDB `EXPLAIN ANALYZE` and SQLite `EXPLAIN QUERY PLAN` for
the dashboard aggregate. The captured output is in
[plan-output.txt](./plan-output.txt).

- DuckDB's `READ_PARQUET` scan read one file and scanned all 17 row groups,
  processing 2,000,000 rows. It projected `machine_id`, `site`, `technician`,
  and `part_price`, then `HASH_GROUP_BY` produced 350 groups.
- DuckDB reported 0.0373 seconds total for this plan capture. The displayed
  operator times are measured execution details, not a substitute for the
  separate repeated benchmark.
- SQLite reported `SCAN report_history` and `USE TEMP B-TREE FOR GROUP BY`.
  `EXPLAIN QUERY PLAN` describes the selected access strategy; it does not
  report actual elapsed query execution.

The plan output contains Unicode box-drawing characters. On Windows,
`PYTHONIOENCODING=utf-8` avoids the default cp1252 console encoding failure.

## Task 5 — Measure the engine boundary

`boundary.py` times 1,000 individual inserts, 1,000 primary-key lookups, and
batched inserts. Results from this run:

| Operation | SQLite | DuckDB |
|---|---:|---:|
| 1,000 individual inserts | 1.7 ms | 1,705.7 ms |
| 1,000 lookups | 6.1 ms | 955.9 ms |
| Batched inserts | 1.3 ms | 818.6 ms |

These in-memory microbenchmarks show the cost of repeatedly issuing small
OLTP-style statements to DuckDB. SQLite is the better fit for frequent
individual writes and point lookups; DuckDB is the better fit for bulk scans
and analytics. See [boundary-results.txt](./boundary-results.txt).

## Task 6 — Make and document the recommendation

The [operations recommendation](./recommendation.md) keeps transactional
records, operational updates, and live point lookups in SQLite. DuckDB reads
a denormalized Parquet reporting copy for dashboards and month-end analysis.
The memo also assigns refresh ownership, describes stale-data labeling, and
sets row-count and aggregate checks as failure signals.

## Task 7 — Refresh and verify the analytical copy

`refresh.py --check` rebuilds `report_history.parquet` from the SQLite source
using Zstandard compression, then compares row counts and rounded
`SUM(part_price)` values. It was run twice:

| Run | Rows | Sum | Size | Elapsed |
|---|---:|---:|---:|---:|
| 1 | 2,000,000 | 21,000,000.00 | 1,439,663 bytes | 195,943.4 ms |
| 2 | 2,000,000 | 21,000,000.00 | 1,439,663 bytes | 2,537.5 ms |

Both checks matched SQLite. The unusually slow first run is retained as
measured rather than hidden; the second run is not a guaranteed refresh SLA.
The repeatable command outputs are saved in
[refresh-run-1.txt](./refresh-run-1.txt) and
[refresh-run-2.txt](./refresh-run-2.txt).

The check catches row-count and total-value differences, but matching count
and sum alone cannot prove every field is identical or that the source
snapshot is current. A production refresh should build a new file, validate
it, publish it atomically, retain the previous good file on failure, and
record the source snapshot time and last-success time. Label reports with
their data-as-of time and alert the refresh owner on failure or staleness.

## Optional stretchers

- **JSON enrichment:** [stretchers.py](./stretchers.py) creates 50 JSON
  device records from the distinct machine identifiers and joins them to
  Parquet in DuckDB. All 50 machines joined. The records demonstrate the
  JSON/Parquet join; they are synthetic enrichment, not a production device
  registry.
- **Row-group pruning:** the same script inspects `done_on` min/max metadata,
  writes a date-sorted Zstandard Parquet file, and compares an identical
  one-month query. The unsorted file's date range overlaps all 17 row groups;
  the sorted file's range overlaps 1. Both return 68,820 rows and a sum of
  722,610.00. `EXPLAIN ANALYZE` confirmed 17/17 row groups scanned for the
  unsorted file and 1/17 for the sorted file. Five-run medians were 17.92 ms
  unsorted and 6.18 ms sorted. The sorted file is 6,922,974 bytes, so this
  layout trades a larger file (compared with the refreshed source Parquet)
  for narrower date statistics.
- **Zstandard compression and refresh:** completed by Task 7; the refreshed
  source file is 1,439,663 bytes and passed both validation checks.

## Portfolio evidence

- [History preparation script](./prepare.py) and [Parquet export script](./to_parquet.py)
- [Interleaved benchmark output](./race-results.txt)
- [DuckDB and SQLite plan output](./plan-output.txt)
- [Point workload output](./boundary-results.txt)
- [Refresh verification, run 1](./refresh-run-1.txt) and [run 2](./refresh-run-2.txt)
- [Optional JSON and row-group exercise](./stretchers.py) with [captured results](./stretchers-results.txt)
- [Operations recommendation](./recommendation.md)
- [Benchmark notes](./duckdb-notes.md)
- [Reflection 6](../Reflections/ref06.md)
- [Next: Module 6b — Polyglot Persistence](../Module06b/README.md)

## Summary

This module built and verified a compact Parquet reporting copy, measured its
analytical speed advantage, and confirmed that SQLite remains the better
choice for point writes and lookups. A checked, time-labelled refresh keeps
the analytical copy useful without replacing the transactional source.
