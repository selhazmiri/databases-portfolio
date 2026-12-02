# Legacy schema ER audit

The legacy database was rebuilt from [setup.sql](./setup.sql). It contains
four machines, four parts rows, and four maintenance jobs.

## Entities and attributes

| Entity | Intended attributes | Intended key |
|---|---|---|
| Machine | machine name, serial number, site, installed date | `machine_id`; unique `serial_no` |
| Technician | technician name | `technician_id` |
| MaintenanceJob | machine, technician, completion date | `job_id` |
| Part | description, unit price | `part_no` |
| JobPart | job and part association | `(job_id, part_no)` |

## Reconstructed Mermaid ER model

```mermaid
erDiagram
    MACHINE ||--o{ MAINTENANCE_JOB : has
    TECHNICIAN ||--o{ MAINTENANCE_JOB : performs
    MAINTENANCE_JOB ||--o{ JOB_PART : contains
    PART ||--o{ JOB_PART : used_in

    MACHINE {
        int machine_id PK
        string serial_no UK
        string site
        date installed
    }
    TECHNICIAN {
        int technician_id PK
        string technician_name
    }
    MAINTENANCE_JOB {
        int job_id PK
        int machine_id FK
        int technician_id FK
        date done_on
    }
    JOB_PART {
        int job_id PK, FK
        string part_no PK, FK
    }
    PART {
        string part_no PK
        string description
        decimal unit_price
    }
```

## Cardinality evidence

```sql
SELECT job_id, parts_used,
       LENGTH(parts_used) -
       LENGTH(REPLACE(parts_used, ',', '')) + 1 AS n_parts
FROM maint_job;

SELECT COUNT(*) AS jobs,
       COUNT(DISTINCT machine_name) AS machines
FROM maint_job;
```

Observed results:

| job_id | parts_used | n_parts |
|---:|---|---:|
| 1 | P-1001,P-1002 | 2 |
| 2 | P-1003 | 1 |
| 3 | P-1001 | 1 |
| 4 | NULL | NULL |

The count confirms a job can list more than one part. The legacy column models
neither a relationship nor an atomic 1NF value reliably, so the intended
relationship is m:n and requires `job_part`.

## Integrity defect 1 — orphan jobs

```sql
SELECT m.job_id, m.machine_name
FROM maint_job m
LEFT JOIN machine x ON m.machine_name = x.machine_name
WHERE x.machine_name IS NULL;
```

Result: `(3, cnc-05)`.

Production impact: the job cannot be attributed to a real machine or site.

## Integrity defect 2 — duplicate natural keys

```sql
SELECT part_no, COUNT(*) AS copies
FROM part
GROUP BY part_no
HAVING COUNT(*) > 1;
```

Result: `(P-1003, 2)`.

Production impact: duplicate part records cause incorrect inventory counts
and purchasing decisions.

## Integrity defect 3 — text prices

```sql
SELECT part_no, unit_price
FROM part
WHERE unit_price < '15';
```

This uses text ordering instead of numeric money. Production impact:
invoice, margin, and purchase comparisons can be wrong.

Actual result for the legacy data:

```text
P-1001  12.50
P-1002  48.00
P-1003   9.90
P-1003   9.90
```

The query example is misleading by itself because text values can appear
plausibly ordered. A numeric comparison, such as `unit_price > 40`, will also
depend on storage and conversion rules rather than a declared decimal domain.

## Integrity defect 4 — invalid dates

```sql
SELECT machine_name, installed
FROM machine
WHERE installed NOT GLOB
      '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]';
```

Result: `(RANDOM-NAME, unknown)`.

Production impact: machine age and lifecycle calculations are unreliable.

## Integrity defect 5 — hidden m:n list

```sql
SELECT j.job_id, p.description
FROM maint_job j
JOIN part p ON p.part_no = j.parts_used;
```

Direct join result: jobs 2 and 3 match only because `P-1003` and `P-1001`
are single-part text values. The duplicate `P-1003` row produces two joined
rows for job 2.

```text
job_id  description
------  -----------------
2       Coolant filter
2       Coolant filter
3       Ball bearing 6203
```

The multi-part job 1 value (`P-1001,P-1002`) is silently lost. The join also
cannot distinguish repeated part rows from one valid natural-key row.

Production impact: maintenance reports cannot reliably identify every part
used by a job.
