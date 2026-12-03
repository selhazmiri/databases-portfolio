# Module 5 — Normalization vs. Denormalization

## Study goals

By the end of this module, I can:

1. Derive functional dependencies from a relation and identify candidate keys.
2. Normalize a relation to 1NF, 2NF, and 3NF, and explain which anomalies each
   step removes.
3. Deliberately denormalize a read path and predict its write and storage costs.
4. Measure query latency, write cost, and database size before and after a
   design change.
5. Choose and defend a normalization level for a specific workload.

## Table of contents

- [Dataset setup](#dataset-setup)
- [Task 1 — See it: dependencies and diagrams](#task-1--see-it-dependencies-and-diagrams)
- [Task 2 — Break it: anomalies](#task-2--break-it-anomalies)
- [Task 3 — Build it: normalize to 3NF](#task-3--build-it-normalize-to-3nf)
- [Task 4 — Race it: dashboard queries](#task-4--race-it-dashboard-queries)
- [Task 5 — Price it: updates, storage, and index](#task-5--price-it-updates-storage-and-index)
- [Task 6 — Decide and defend](#task-6--decide-and-defend)
- [Task 7 — Harvest and stretch](#task-7--harvest-and-stretch)
- [Portfolio checklist audit](#portfolio-checklist-audit)
- [Personal reflection](#personal-reflection)

## Dataset setup

Created `Module05/normalize.db` and generated the flat dataset using recursive
sequences for 20,000 jobs and 10 part rows per job. This produces 200,000 rows.
`part_price` is deliberately formatted with `printf('%.2f', ...)`, so it is
stored as text in the flat table; the normalized `part` table casts it to
`REAL`.

| Dataset check | Result |
|---|---:|
| `flat_jobpart` rows | 200,000 |
| Distinct jobs | 20,000 |
| Distinct machines | 50 |
| Distinct parts | 10 |
| `typeof(part_price)` in flat data | `text` |

The generation uses a `CROSS JOIN`: 20,000 jobs × 10 parts = 200,000 rows.
To reproduce the dataset and schema from PowerShell, run
`Get-Content -Raw Module05\setup.sql | sqlite3 Module05\normalize.db`.
The script drops and recreates its Module 5 tables in the target database.

## Task 1 — See it: dependencies and diagrams

For the five-row example, the intended domain assumptions imply these
functional dependencies:

| Functional dependency | Classification |
|---|---|
| `job_id → machine_id, technician, done_on` | Domain assumption: one machine, technician, and completion date per job |
| `machine_id → site` | Domain assumption: each machine has one current site |
| `part_no → part_price` | Domain assumption: each part number has one current price |
| `(job_id, part_no) →` the attributes of a job-part row | Candidate key for a row in the job-parts relation |

In the sample, `(job_id, part_no)` identifies each job-part row. The displayed
rows alone do not prove the dependencies: they must be guaranteed by the
business rules. In particular, a historical-price model might require price
to depend on both `part_no` and time rather than on `part_no` alone.

The FD list and both ER sketches are in
[normalization-notes.md](./normalization-notes.md). The module also asks for
an LLM FD-list comparison and a pod discussion; those activities were not
captured.

## Task 2 — Break it: anomalies

Created `flat5` with the five supplied rows and ran each anomaly separately.

### Update anomaly

```sql
UPDATE flat5
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-01';
```

The update touched **3 rows**. The repeated site fact had to be changed on
every row for that machine. Two concurrent sessions updating the same
denormalized fact can contend for the SQLite write lock; after serialization,
one successful later update can overwrite the other's site value.

### Insert anomaly

Added a part that no job uses, without inventing a job:

```sql
INSERT INTO flat5(job_id, machine_id, site, technician, part_no, part_price)
VALUES (NULL, NULL, NULL, NULL, 'P-0004', 9.25);
```

The row was accepted because the example table has no `NOT NULL` constraints.
This represents the part and its price, but leaves the job-related columns
null, demonstrating why the flat structure mixes independent facts.

### Delete anomaly

```sql
DELETE FROM flat5
WHERE job_id = 1 AND part_no = 'P-0002';
```

One row was deleted. It was the last row for `P-0002`, so the table no longer
records that part's existence or its price of `7.00`; the remaining row count
for `P-0002` was zero.

## Task 3 — Build it: normalize to 3NF

Decomposed the flat data into four relations:

```sql
CREATE TABLE machine(
    machine_id TEXT PRIMARY KEY,
    site TEXT NOT NULL
);

CREATE TABLE part(
    part_no TEXT PRIMARY KEY,
    part_price REAL NOT NULL
);

CREATE TABLE job(
    job_id INTEGER PRIMARY KEY,
    machine_id TEXT NOT NULL REFERENCES machine(machine_id),
    technician TEXT NOT NULL,
    done_on TEXT NOT NULL
);

CREATE TABLE job_part(
    job_id INTEGER REFERENCES job(job_id),
    part_no TEXT REFERENCES part(part_no),
    PRIMARY KEY (job_id, part_no)
);
```

Loaded each relation using distinct facts from `flat_jobpart`, casting
`part_price` to `REAL`. The row-count check and full join both reproduced the
source data:

| Relation/check | Rows |
|---|---:|
| `machine` | 50 |
| `part` | 10 |
| `job` | 20,000 |
| `job_part` | 200,000 |
| `flat_jobpart` | 200,000 |
| Join of normalized relations | 200,000 |
| Foreign-key violations | 0 |

Here, 1NF keeps part rows atomic, 2NF removes the partial dependency
`part_no → part_price` from a job-part row, and 3NF removes the transitive
dependency `machine_id → site` from job rows. The decomposition assumes each
job has exactly one technician and one machine. The reproducible flat-data
generation, normalized DDL and inserts, dimensions, report table, indexes,
and row-count checks are in [setup.sql](./setup.sql); it was run against a
fresh validation database and produced 200,000 flat rows, 200,000 joined
rows, and zero foreign-key violations.

## Task 4 — Race it: dashboard queries

Built `report_jobpart` by joining the normalized tables and copying
machine/site, technician, part, and price onto each report row. The initial
report contained 200,000 rows and had an index on `machine_id`.

The first warm-cache four-table comparison gave:

| Query | Time |
|---|---:|
| Normalized four-table join | 152.831 ms |
| Denormalized report query with index | 202.326 ms |

This result showed that one wide table is not automatically faster. The
planner used `SCAN report_jobpart USING INDEX ix_report_machine` followed by
a temporary B-tree for grouping; walking the full index and fetching table
rows cost more than a table scan.

### Added dimensions and six-table comparison

Added `vendor` (10 rows) and `site_dim` (2 rows), then rebuilt the report table
with vendor and region columns. Both six-table and wide-table queries returned
**3,500 groups** totaling **722,610.0**.

| Query | Warm-cache time |
|---|---:|
| Normalized six-table join | 213.728 ms |
| Denormalized report query | 365.867 ms |

The query results matched at this stage. In a later update experiment,
`cnc-02`'s site was changed but its copied report `region` became stale. The
copied region was synchronized from `site_dim` before the final equivalence
comparison.

### Dashboard comparison after dropping the report index

After dropping `ix_report_machine`, the plan became a sequential scan with a
temporary B-tree for grouping. Both queries were warmed before timing. Their
results matched exactly: 3,500 groups and 722,610.0 total, with zero
one-sided rows in either direction.

| Design | Dashboard query (warm cache) |
|---|---:|
| Normalized six-table join | 237.755 ms |
| Denormalized report table, index dropped | 179.528 ms |

The report query improved compared with the earlier indexed run. This is a
negative result worth keeping: an index can hurt when the query needs most of
the table and the index causes extra row lookups. The captured normalized and
denormalized plans, including the with-index comparison, are in
[query-plans.md](./query-plans.md).

## Task 5 — Price it: updates, storage, and index

Changed `cnc-02`'s site to Bielefeld in both designs. The normalized update
changed one `machine` row; the report table had to change every copied row for
that machine.

| Design | Rows changed | Update time | Storage (`dbstat`) |
|---|---:|---:|---:|
| Normalized (`job`, `job_part`, `part`, `machine`) | 1 | 0.012155 s | 4,071,424 bytes (3,976 KiB) |
| Denormalized (`report_jobpart`) | 4,000 | 0.199862 s | 14,884,864 bytes (14,536 KiB) |

After dropping the report index, the dashboard query measured 179.528 ms;
with the index, an earlier warm-cache run measured 365.867 ms. Keep benchmark
context in mind: these are local SQLite timings on this generated dataset,
not production service-level guarantees.

### Consolidated measured results

| Engine / comparison | Normalized query | Denormalized query | Rows/groups and result check |
|---|---:|---:|---|
| SQLite, initial four-way join, indexed report | 152.831 ms | 202.326 ms | Timed |
| SQLite, six-way dimensions, indexed report (aggregate timing run) | 217.107 ms | 337.987 ms | 3,500 groups; 722,610.0 |
| SQLite, six-way join with added dimensions, indexed report | 213.728 ms | 365.867 ms | 3,500 groups; 722,610.0 |
| SQLite, six-way join after dropping report index | 237.755 ms | 179.528 ms | 3,500 groups; 722,610.0; exact match |
| DuckDB, six-way join, 3-run median | 35.741 ms | 25.996 ms | 3,500 groups; 722,610.0; exact match |

One additional run before synchronizing copied `region` values measured
231.489 ms and 190.137 ms after dropping the index, but the result comparison
found 70 rows unique to each query. Those timings are excluded from the
equivalent-query comparison because the report data was stale.

| Write/storage measurement | Normalized | Denormalized report |
|---|---:|---:|
| Rows changed for one machine-site update | 1 | 4,000 |
| Update time | 0.012155 s | 0.199862 s |
| `dbstat` storage | 4,071,424 bytes (3,976 KiB) | 14,884,864 bytes (14,536 KiB) |
| Report dashboard time with index | — | 365.867 ms |
| Report dashboard time after dropping index | — | 179.528 ms |

The index-present and index-absent dashboard figures are individual warm-cache
runs, not multi-run statistical estimates. DuckDB timings are medians of three
wall-clock runs.

## Task 6 — Decide and defend

### Recommendation to the operations lead

Operations should serve the dashboard from the denormalized `report_jobpart`
table: in the final warm-cache benchmark it returned the same 3,500 groups
and 722,610.0 total in 179.528 ms, versus 237.755 ms for the normalized join.
Keep the transactional source tables in Third Normal Form (3NF) so each fact
is stored once and updates remain consistent. The trade-off is material: one
site change updated 1 normalized row but 4,000 report rows, and the report
table used 14,536 KiB versus 3,976 KiB for the normalized tables. Keep the
report table fresh with a scheduled, transactional rebuild from the
normalized source tables at a cadence agreed with operations; publish the
refreshed table only after the rebuild succeeds. This avoids fragile
row-by-row synchronization triggers for a large derived table while ensuring
a failed refresh does not replace the last good dashboard data. The benchmark
also showed that dropping `ix_report_machine` improved the report query from
365.867 ms to 179.528 ms, so retain the index-free scan unless later workload
measurements justify adding an index.

The memo is also saved separately in [recommendation.md](./recommendation.md).

## Task 7 — Harvest and stretch

### Curiosities for the pod

- `CROSS JOIN` multiplies 20,000 jobs by 10 parts to create 200,000 rows.
- `printf('%.2f', ...)` stores formatted money as `TEXT` in the flat table.
- `dbstat` reports storage by database object.
- `DISTINCT` in the decomposition assumes each job has one technician and
  other job-level facts are consistent.
- The query planner can choose an index scan that is slower than a table scan.
- Updating one machine site changed 1 normalized row but 4,000 report rows.
- Dropping the report index improved the dashboard query in this test.

The prompt asks for a curiosity swap with a pod; that conversation was not
captured. The curiosities and source links are collected in
[harvest-and-stretch.md](./harvest-and-stretch.md).

### DuckDB stretcher

Loaded the same eight tables into `normalize.duckdb`: `flat_jobpart`,
`machine`, `part`, `job`, `job_part`, `site_dim`, `vendor`, and
`report_jobpart`. The two dashboard queries returned identical results:
**3,500 groups** totaling **722,610.0**. Each query was warmed; the timings
are medians of three wall-clock runs including fetching all result rows.

| DuckDB dashboard query | Median wall time |
|---|---:|
| Normalized six-table join | 35.741 ms |
| Denormalized report query | 25.996 ms |

DuckDB makes the normalized query fast at this tested scale, so a separate
report table may not be operationally necessary. However, the denormalized
query remained about 27% faster in this run. The decision still depends on
production workload, concurrency, freshness requirements, and the cost of
maintaining duplicated data. More detail is in
[harvest-and-stretch.md](./harvest-and-stretch.md).

## Portfolio checklist audit

| Requested evidence | Status | Artifact/result |
|---|---|---|
| Reproducible setup script for about 200,000 flat rows | Complete | [setup.sql](./setup.sql); validated with 200,000 flat rows |
| FD list, two ER sketches, and anomaly examples | Complete | [normalization-notes.md](./normalization-notes.md) |
| 3NF DDL, inserts, and integrity row-count check | Complete | [setup.sql](./setup.sql); 200,000 flat rows, 200,000 joined rows, zero FK violations |
| Report-table DDL and benchmark measurements | Complete | [setup.sql](./setup.sql), consolidated table above |
| `EXPLAIN QUERY PLAN` for both designs | Complete | [query-plans.md](./query-plans.md) |
| Recommendation with benchmark numbers and staleness strategy | Complete | [recommendation.md](./recommendation.md); scheduled transactional rebuild |
| Reflection following the provided template | Complete | [ref05.md](../Reflections/ref05.md) |
| Curiosities with source links | Complete | [harvest-and-stretch.md](./harvest-and-stretch.md) |
| DuckDB comparison | Complete | [normalize.duckdb](./normalize.duckdb), summarized above |

## Personal reflection

I learned that normalization is not only about cleaner table design; it
reduces the number of places where an update must be made and prevents facts
from disappearing with unrelated rows. The measurements challenged my
assumption that a denormalized table or an index is always faster: the result
changed with the query plan, and DuckDB made the normalized join quick. I
would keep transactional facts in 3NF and add a denormalized dashboard table
only when its measured read benefit justifies the extra storage and the work
needed to keep it fresh.

## Summary

Module 5 compares normalized and denormalized designs using functional dependencies, anomaly tests, and measured workload costs.
