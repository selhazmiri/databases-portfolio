# Module 5 dashboard query plans

Captured with SQLite `EXPLAIN QUERY PLAN` on `normalize.db` after the report
index was dropped. The dashboard filter is `done_on >= date('2026-03-01')`.

## A — normalized six-table join

```sql
EXPLAIN QUERY PLAN
SELECT m.machine_id, m.site, sd.region, j.technician, v.vendor,
       SUM(p.part_price) AS cost
FROM job j
JOIN machine m ON m.machine_id = j.machine_id
JOIN site_dim sd ON sd.site = m.site
JOIN job_part jp ON jp.job_id = j.job_id
JOIN part p ON p.part_no = jp.part_no
JOIN vendor v ON v.part_no = p.part_no
WHERE j.done_on >= date('2026-03-01')
GROUP BY m.machine_id, m.site, sd.region, j.technician, v.vendor;
```

```text
QUERY PLAN
|--SCAN jp
|--SEARCH j USING INTEGER PRIMARY KEY (rowid=?)
|--SEARCH m USING INDEX sqlite_autoindex_machine_1 (machine_id=?)
|--SEARCH sd USING INDEX sqlite_autoindex_site_dim_1 (site=?)
|--SEARCH p USING INDEX sqlite_autoindex_part_1 (part_no=?)
|--SEARCH v USING INDEX sqlite_autoindex_vendor_1 (part_no=?)
`--USE TEMP B-TREE FOR GROUP BY
```

## B — denormalized report scan, index dropped

```sql
EXPLAIN QUERY PLAN
SELECT machine_id, site, region, technician, vendor, SUM(part_price) AS cost
FROM report_jobpart
WHERE done_on >= date('2026-03-01')
GROUP BY machine_id, site, region, technician, vendor;
```

```text
QUERY PLAN
|--SCAN report_jobpart
`--USE TEMP B-TREE FOR GROUP BY
```

## Report index comparison

With `ix_report_machine` recreated temporarily, the same report query planned
as:

```text
QUERY PLAN
|--SCAN report_jobpart USING INDEX ix_report_machine
`--USE TEMP B-TREE FOR GROUP BY
```

With the index present, the planner scanned the full index and fetched rows
from the report table. In this workload the sequential table scan after
dropping the index was faster.
