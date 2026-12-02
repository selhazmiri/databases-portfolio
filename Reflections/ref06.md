# Reflection — Module 6a: The Analytical Engine

This module changed the report from a database concern into a fresh,
verified data-copy concern. I learned that SQLite and DuckDB are strongest
for different workloads: SQLite handled individual writes and lookups, while
DuckDB read fewer columns and grouped two million rows quickly.

The most important result was the exact comparison: both engines had to
return equivalent data before their timings were meaningful. The refresh
check should protect against wrong row counts and aggregate totals, while
still recognizing that it does not detect every semantic difference or stale
source-state issue.

I would keep live transactional writes in SQLite and move large, repeated
month-end or dashboard aggregates to a refreshed Parquet copy. The copy needs
a retryable refresh, an atomic publish, a last-success timestamp, and an
automated row-count and checksum-style check.
