# Module 4 — Data Integrity, Constraints & Edge Triggers

[← Back to front page](../README.md) | [Reflection 4](../Reflections/ref04.md)

This module makes SQLite refuse invalid edge data through constraints,
generated columns, replay-safe writes, triggers, views, and read-only access.

## Learning goals

1. Define `NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY`, and
   `STRICT` tables.
2. Derive values with generated columns.
3. Use triggers for alarms and audit trails.
4. Ingest replayed readings safely with UPSERT.
5. Compare SQLite access controls with server roles and row-level security.

## Table of contents

- [Setup](#setup)
- [Task A — Study integrity layers](#task-a--study-integrity-layers)
- [Task B — Share and discuss](#task-b--share-and-discuss)
- [Task 1 — Prove constraints](#task-1--prove-constraints)
- [Task 2 — Idempotent ingestion](#task-2--idempotent-ingestion)
- [Task 3 — Alarm and audit triggers](#task-3--alarm-and-audit-triggers)
- [Task 4 — Access control](#task-4--access-control)
- [Task 5 — Trigger timing stretcher](#task-5--trigger-timing-stretcher)

## Setup

Rebuild the database from the repository root:

```powershell
Get-Content -Raw Module04\setup.sql | sqlite3 Module04\edge.db
```

The setup creates strict sensor and reading tables, a generated `energy_j`
column, and foreign-key enforcement for the connection.

## Task A — Study integrity layers

Entity integrity identifies complete rows, referential integrity validates
relationships, and domain integrity validates meaningful values.

[integrity-notes.md](./integrity-notes.md) records the unconstrained scratch
table, constrained inserts, `NULL` behavior, and plausible-but-wrong values.

## Task B — Share and discuss

The agreed points and unresolved pod questions are also in
[integrity-notes.md](./integrity-notes.md).

## Task 1 — Prove constraints

Run the setup and execute:

```sql
INSERT INTO sensor
VALUES (1,'cnc-01','temp_c','degC'),
       (2,'cnc-01','vib_rms','mm/s');

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00',41.5,1);
```

The invalid-domain, invalid-type, missing-reference, and duplicate-natural-key
cases are separately attempted and recorded in
[constraint-evidence.md](./constraint-evidence.md).

## Task 2 — Idempotent ingestion

Run:

```powershell
uv run python Module04\ingest.py Module04\readings.csv
uv run python Module04\ingest.py Module04\readings.csv
```

The script binds readings with `executemany` and uses UPSERT against
`(sensor_id, ts)`. The second run updates existing keys rather than inserting
duplicates.

Evidence: [ingest.py](./ingest.py), [readings.csv](./readings.csv), and
[ingest-results.txt](./ingest-results.txt).

## Task 3 — Alarm and audit triggers

`setup.sql` creates:

- `trg_vib_alarm`, raising an alarm after vibration above `2.0`
- `trg_reading_audit`, recording old and new values after updates

Run [trigger-test.sql](./trigger-test.sql) to insert alarm and audit evidence.
The trigger-cost result is in [trigger-benchmark.txt](./trigger-benchmark.txt).
Run [trigger_benchmark.py](./trigger_benchmark.py) to measure 10,000 rows.

## Task 4 — Access control

The setup creates `machine_health`, a reporting view that hides direct
operational-table access. The module records read-only connection mode,
Windows file access, and the server-role alternative.

Evidence: [access-control.md](./access-control.md).

On Windows, use `attrib +R` and `attrib -R` for a local file-level
demonstration. On POSIX, use `chmod 444` and restore with `chmod 644`.

## Task 5 — Trigger timing stretcher

[trigger-timing.sql](./trigger-timing.sql) temporarily switches the alarm
trigger to `BEFORE INSERT`, tests whether the new reading is visible, and
restores `AFTER INSERT`.

Evidence: [trigger-timing.txt](./trigger-timing.txt).

## Portfolio evidence

- [ ] [setup.sql](./setup.sql) and [edge.db](./edge.db)
- [ ] [integrity-notes.md](./integrity-notes.md)
- [ ] [constraint-evidence.md](./constraint-evidence.md)
- [ ] [ingest.py](./ingest.py), [readings.csv](./readings.csv), and
  [ingest-results.txt](./ingest-results.txt)
- [ ] [trigger-test.sql](./trigger-test.sql), alarm/audit output, and
  [trigger-benchmark.txt](./trigger-benchmark.txt) and
  [trigger_benchmark.py](./trigger_benchmark.py)
- [ ] [access-control.md](./access-control.md)
- [ ] [Reflection 4](../Reflections/ref04.md)
- [ ] Stretcher: [trigger-timing.sql](./trigger-timing.sql)
