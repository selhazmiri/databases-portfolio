# Module 5 — Harvest and stretch

## Curiosities to bring to the pod

- `CROSS JOIN`: 20,000 jobs × 10 parts = 200,000 rows
- `printf('%.2f', ...)` and money stored as `TEXT`
- `dbstat` page counts and storage totals
- `DISTINCT` in the normalization inserts
- Query planner choosing an index scan over a table scan
- One site update touching 1 normalized row versus 4,000 report rows
- Denormalized dashboard query slower with its index, faster after dropping it

### Sources for the curiosities

- SQLite `CROSS JOIN` behavior: [SELECT and join syntax](https://www.sqlite.org/lang_select.html#special_handling_of_cross_join)
- SQLite `printf()` and formatting functions: [Core functions](https://www.sqlite.org/lang_corefunc.html#printf)
- SQLite storage classes and type affinity: [Datatypes in SQLite](https://www.sqlite.org/datatype3.html)
- SQLite per-object page measurements: [`dbstat` virtual table](https://www.sqlite.org/dbstat.html)
- SQLite query planner output: [`EXPLAIN QUERY PLAN`](https://www.sqlite.org/eqp.html)
- SQLite `DISTINCT` duplicate removal: [SELECT processing](https://www.sqlite.org/lang_select.html#removal_of_duplicate_rows_distinct)

## Stretcher — DuckDB dashboard benchmark

Loaded the same eight source tables from `normalize.db` into
[normalize.duckdb](./normalize.duckdb): `flat_jobpart`, `machine`, `part`,
`job`, `job_part`, `site_dim`, `vendor`, and `report_jobpart`.

Both dashboard queries use the `done_on >= 2026-03-01` filter, group by
machine, site, region, technician, and vendor, and return identical results:
**3,500 groups** with a total cost of **722,610.0**. Each query was warmed
before timing; the following are medians of three wall-clock runs, including
fetching all result rows:

| DuckDB query | Median wall time |
|---|---:|
| Normalized six-table join | 35.741 ms |
| Denormalized `report_jobpart` | 25.996 ms |

DuckDB makes the normalized query fast enough for this tested dashboard, so a
separate denormalized table may not be operationally necessary at this scale.
It does not eliminate the measured performance difference: the denormalized
query was about 27% faster in this run. Keeping the dashboard normalized would
avoid duplicated facts and refresh-staleness risk; reassess with production
data, concurrency, and freshness requirements before deciding.
