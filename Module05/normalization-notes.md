# Module 5 normalization notes

## Functional dependencies and key

Relation:

```text
flat_jobpart(job_id, machine_id, site, technician, part_no, part_price, done_on)
```

Candidate key for a job-part row: `(job_id, part_no)`, assuming a part appears
at most once in a job.

| Functional dependency | Status |
|---|---|
| `job_id → machine_id, technician, done_on` | Domain rule assumed: each job has one machine, technician, and completion date |
| `machine_id → site` | Domain rule assumed: each machine has one current site |
| `part_no → part_price` | Domain rule assumed for current price; historical prices would need a time-qualified key |
| `(job_id, part_no) →` all job-part row attributes | Candidate-key dependency under the assumptions above |

These are domain assumptions, not facts proven by five sample rows. The
five-row extract only demonstrates that the values happen to agree there.

## ER sketches

### Original flat relation

```mermaid
erDiagram
    FLAT_JOBPART {
        int job_id
        string machine_id
        string site
        string technician
        string part_no
        real part_price
        date done_on
    }
```

The flat design repeats job-, machine-, and part-level facts on every
job-part row.

### Decomposed design

```mermaid
erDiagram
    MACHINE ||--o{ JOB : runs
    JOB ||--|{ JOB_PART : contains
    PART ||--o{ JOB_PART : used_in
    MACHINE {
        string machine_id PK
        string site
    }
    JOB {
        int job_id PK
        string machine_id FK
        string technician
        date done_on
    }
    PART {
        string part_no PK
        real part_price
    }
    JOB_PART {
        int job_id PK, FK
        string part_no PK, FK
    }
```

`JOB_PART` resolves the many-to-many relationship between jobs and parts.
Machine site and part price are each stored once in their own relation.

## Anomaly examples

The examples use the five-row `flat5` table in the Module 5 exercise.

```sql
CREATE TABLE flat5(
  job_id INTEGER, machine_id TEXT, site TEXT,
  technician TEXT, part_no TEXT, part_price REAL
);

INSERT INTO flat5 VALUES
  (1,'cnc-01','Gütersloh','tech-0','P-0001',6.00),
  (1,'cnc-01','Gütersloh','tech-0','P-0002',7.00),
  (2,'cnc-02','Gütersloh','tech-1','P-0001',6.00),
  (2,'cnc-02','Gütersloh','tech-1','P-0003',8.50),
  (3,'cnc-01','Gütersloh','tech-0','P-0003',8.50);
```

### Update anomaly

```sql
UPDATE flat5 SET site = 'Bielefeld' WHERE machine_id = 'cnc-01';
```

Result: **3 rows touched**. Every repeated `cnc-01` row had to be changed.
Concurrent SQLite writers serialize; a later successful update can overwrite
an earlier site change, leaving the repeated copies dependent on update order.

### Insert anomaly

```sql
INSERT INTO flat5(job_id, machine_id, site, technician, part_no, part_price)
VALUES (NULL, NULL, NULL, NULL, 'P-0004', 9.25);
```

Result: one unused part was inserted without inventing a job, but the
job-related attributes had to be null because part facts and job facts share
one table.

### Delete anomaly

```sql
DELETE FROM flat5 WHERE job_id = 1 AND part_no = 'P-0002';
SELECT COUNT(*) FROM flat5 WHERE part_no = 'P-0002';
```

Result: one row was deleted, and the count for `P-0002` became `0`. Its last
recorded price (`7.00`) and its existence in the dataset disappeared along
with the job-part association.
