# Operations recommendation: analytical report copy

## Memo

Lea Winter and Yasmin Kaya should keep Kortmann's operational and
transactional work in SQLite and publish the historical report as a Parquet
analytical copy. The copy should contain the flat monthly-report columns so
dashboard and month-end queries avoid repeated joins. Keep machine, job,
technician, part, and site facts in SQLite's transactional schema; do not move
individual operational writes or live point lookups into DuckDB.

On this machine, five interleaved runs measured a 2,946.5 ms SQLite dashboard
median and a 31.1 ms DuckDB median (94.9 times faster). The monthly report
measured 2,386.0 ms in SQLite and 83.0 ms in DuckDB (28.7 times faster).
The SQLite database was 112,685,056 bytes; initial Parquet was 2,325,330
bytes, and the Zstandard refresh was 1,439,663 bytes. These are measurements
of this workload and hardware, not service-level guarantees.

The refresh should run nightly after the production shift from a consistent
reporting snapshot. Its owner should build and validate a replacement before
publishing it atomically, retaining the last known-good file if validation or
publication fails. Record the source snapshot time and last successful
refresh time, alert the owner on failures, and compare the refreshed row count
and aggregate total with the source. The current `refresh.py --check` provides
the row-count and `SUM(part_price)` checks, but these checks alone cannot
prove that every row and field is identical.

If the copy is one day old, label the report with its data-as-of date and do
not present it as live. A stale copy can hide a new job or a corrected fact;
it is acceptable only for clearly date-labelled end-of-day control reports,
not operational decisions requiring current data. A failed or overdue
refresh should be visible to report users rather than silently serving an
unknown snapshot.

DuckDB is the wrong engine for this workload's roughly 1,000 individual
inserts or primary-key lookups. The measured boundary run took 1,705.7 ms
for DuckDB inserts and 955.9 ms for lookups, compared with 1.7 ms and
6.1 ms in SQLite. Batched inserts improved DuckDB to 818.6 ms, but SQLite
still completed them in 1.3 ms. SQLite remains the source of truth; DuckDB
is the analytical read layer.
