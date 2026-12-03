# DuckDB benchmark notes

## Dataset and export

| Check | Result |
|---|---:|
| `history.db` rows | 2,000,000 |
| Parquet rows | 2,000,000 |
| SQLite `SUM(part_price)` | 21,000,000.00 |
| Parquet `SUM(part_price)` | 21,000,000.00 |
| SQLite database size | 112,685,056 bytes |
| Initial Parquet size | 2,325,330 bytes |
| Zstandard refreshed Parquet size | 1,439,663 bytes |

The initial Parquet file is about 48.5 times smaller than SQLite; the final
Zstandard file is about 78.3 times smaller. The source schema was normalized
to the seven Module 6a report columns before the history was generated. Row
count and aggregate sum matched between SQLite and Parquet.

## Interleaved race

Five timed runs were recorded for each engine after warm-up. SQLite and
DuckDB were run in an alternating order for each workload. The values below
are the median and observed min-to-max range on this machine.

| Query | SQLite median | SQLite spread | DuckDB median | DuckDB spread | Ratio |
|---|---:|---|---:|---|---:|
| Dashboard | 2,946.5 ms | 2,930.5–3,308.4 ms | 31.1 ms | 28.5–32.4 ms | 94.9× |
| Monthly | 2,386.0 ms | 2,345.5–2,408.5 ms | 83.0 ms | 80.3–86.3 ms | 28.7× |

Raw captured output is in [race-results.txt](./race-results.txt).

## Physical plan

The dashboard aggregate's DuckDB plan reported 0.0373 seconds total and
scanned one Parquet file, all 17 row groups, and 2,000,000 rows. The scan
projected only `machine_id`, `site`, `technician`, and `part_price`.
`HASH_GROUP_BY` emitted 350 groups. The SQLite plan reported
`SCAN report_history` and `USE TEMP B-TREE FOR GROUP BY`.

DuckDB `EXPLAIN ANALYZE` executes the query and includes measured operator
information. SQLite `EXPLAIN QUERY PLAN` reports the access strategy, not
elapsed execution. The captured output is in
[plan-output.txt](./plan-output.txt).

## Engine boundary

| Operation | SQLite | DuckDB |
|---|---:|---:|
| 1,000 individual inserts | 1.7 ms | 1,705.7 ms |
| 1,000 primary-key lookups | 6.1 ms | 955.9 ms |
| Batched inserts | 1.3 ms | 818.6 ms |

The point workload is strongly better on SQLite. Batching reduced the
per-statement cost but did not change this workload's engine boundary. Raw
output is in [boundary-results.txt](./boundary-results.txt).

## Refresh verification

Two `refresh.py --check` runs successfully rebuilt the Zstandard Parquet and
matched the SQLite row count and rounded aggregate sum:

| Run | Rows | Sum | File size | Elapsed |
|---|---:|---:|---:|---:|
| 1 | 2,000,000 | 21,000,000.00 | 1,439,663 bytes | 195,943.4 ms |
| 2 | 2,000,000 | 21,000,000.00 | 1,439,663 bytes | 2,537.5 ms |

The first elapsed time was much higher than the second; both are reported
without treating either as a guaranteed service time. Captured runs:
[run 1](./refresh-run-1.txt) and [run 2](./refresh-run-2.txt).

The check verifies row count and aggregate value, but it does not independently
verify every field, row key, source-snapshot consistency, or freshness. A
production pipeline should record source and completion timestamps, retain a
last-known-good published file until the new copy is validated, and alert on
failed or overdue refreshes.

## Optional JSON and row-group exercises

`stretchers.py` creates 50 synthetic JSON device records from the distinct
machine identifiers in Parquet and joins them back to the report. All 50
machines matched; the JSON is demonstration data, not a production device
registry.

The script inspects `done_on` min/max metadata and writes a date-sorted
Zstandard Parquet file. For the month from 2026-03-01 inclusive to 2026-04-01
exclusive, the unsorted file's statistics overlap all 17 row groups, while
the sorted file's statistics overlap one. Both queries returned 68,820 rows
with a sum of 722,610.00. `EXPLAIN ANALYZE` confirmed that the unsorted query
scanned 17/17 row groups and the sorted query scanned 1/17. Five-run medians
were 17.92 ms for the unsorted file and 6.18 ms for the sorted file. The
sorted file measured 6,922,974 bytes, larger than the 1,439,663-byte
refreshed source file; row-group pruning improves selectivity here but the
sorted copy costs additional storage.

Captured output is in [stretchers-results.txt](./stretchers-results.txt).
