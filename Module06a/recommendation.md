# Operations recommendation: analytical report copy

## Memo

Lea Winter and Yasmin Kaya should keep Kortmann's operational and transactional
work in SQLite and publish the two-year report history as a Parquet analytical
copy. The Parquet copy should contain the flat monthly-report columns, so
dashboard and month-end queries avoid joins and repeated reads. Keep each
machine, job, technician, part, and site fact in SQLite's transactional schema;
do not move one-row writes or live point lookups into DuckDB. In this dataset, five interleaved runs measured a 4033.0 ms SQLite dashboard
median and a 27.6 ms DuckDB median, approximately 146 times faster; the
monthly report measured 3189.1 ms in SQLite and 84.8 ms in DuckDB,
approximately 37.6 times faster. The Snappy-compatible Parquet copy is
2.40 MB, while the Zstandard refresh copy is 1,439,670 bytes.

The refresh should run nightly after the production shift and should rebuild
from `history.db` or, in production, from an exported reporting snapshot. It
must publish a newly completed file atomically and retain the last good copy
until verification succeeds. The refresh owner should receive a failed-job
alert and a timestamp for the newest successful refresh; the run should expose
both row count and `SUM(part_price)` mismatches.

If the copy is one day old, the report can be labeled as of the previous
night and must not be presented as a live result. A stale copy can hide a new
job or a corrected fact, while a slow SQLite report blocks the operational
writer for tens of minutes. A stale 24-hour analytical report is therefore
acceptable only for clearly date-labelled end-of-day control reports and not
for operational decisions that require live data.

DuckDB is the wrong engine for a Kortmann workload that performs roughly 1,000
individual inserts or primary-key lookups; this experiment took 1582.7 ms for
DuckDB inserts and 996.6 ms for lookups, versus 1.9 ms and 2.5 ms in SQLite.
In this case, SQLite remains the source of truth and DuckDB remains the
read-only analytical layer.
