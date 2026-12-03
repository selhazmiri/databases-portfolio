# Reflection 6a

## Take-away

SQLite and DuckDB suit different workloads. SQLite is a good fit for
transactional writes and individual lookups, while DuckDB can process
analytical scans efficiently from Parquet. The analytical copy is useful only
when it is verified, refreshed, and clearly labelled with its data time.

## What was good?

It was useful to compare equivalent queries on the same two-million-row
history instead of assuming which engine would be faster. The five-run
benchmark measured DuckDB at 94.9 times faster for the dashboard aggregate
and 28.7 times faster for the monthly aggregate in this environment. The
Parquet export also matched SQLite's row count and total part price, making
the timing comparison more meaningful.

## What was difficult?

The difficult part was interpreting results without treating one benchmark
as a universal rule. DuckDB was much faster for analytical aggregates, but
SQLite was much faster for the 1,000 individual inserts and lookups. Refresh
checks also have limits: matching row counts and a sum does not prove that
every field is identical or that the source snapshot is fresh.

## Exploration and show stoppers

I built the history dataset, exported it to Parquet, compared query plans,
measured the OLTP-style boundary, and ran two verified Zstandard refreshes.
The optional JSON join and date-sorted Parquet exercise showed that sorting
reduced the monthly query's row-group scan from 17 groups to 1 in this
dataset. On Windows, the query-plan output initially failed because the
console used cp1252 and could not encode its Unicode characters; setting
`PYTHONIOENCODING=utf-8` fixed the capture. The first refresh was much slower
than the second, so both results were kept rather than presenting a
misleading single refresh time.

## Interaction with peers and instructors

No live peer discussion or instructor review was recorded for this module.
The operations recommendation documents the engine choice, accepted
trade-offs, refresh ownership, and stale-data handling so it can be reviewed
with classmates.

## How did you verify AI suggestions?

I ran the preparation, export, benchmark, query-plan, boundary, and refresh
scripts. I checked that SQLite and Parquet each contained 2,000,000 rows and
had a `SUM(part_price)` of 21,000,000.00. I also compared the benchmark
outputs with the recorded plan and checked that the sorted and unsorted
monthly Parquet queries returned the same rows and sum. The scripts and
captured results provide repeatable evidence for the conclusions.

## Help and extra work

The module evidence includes the operations recommendation, benchmark notes,
captured query plans, and two refresh checks. I also completed the optional
JSON-to-Parquet join and row-group pruning comparison. My main extra learning
was that columnar performance and freshness have to be considered together:
the analytical copy can make reports faster, but its refresh and publication
process must make staleness and failures visible.
