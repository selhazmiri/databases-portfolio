# Module 4 — Data Integrity, Constraints & Edge Triggers

[Back to portfolio](../README.md) | [Reflection 4](../Reflections/ref04.md)

This module makes an edge database reject invalid sensor data, safely accept
replayed readings, automatically create alarms and audit records, and provide
reporting access without a database server.

## Table of Contents

- [Learning Goals](#learning-goals)
- [Story — Trusting the Edge](#story--trusting-the-edge)
- [Setup](#setup)
- [Task A — Study integrity layers](#task-a--study-integrity-layers)
- [Task B — Share and discuss](#task-b--share-and-discuss)
- [Task 1 — Prove the constraints](#task-1--prove-the-constraints)
- [Task 2 — Idempotent ingestion with UPSERT](#task-2--idempotent-ingestion-with-upsert)
- [Task 3 — Alarm and audit triggers](#task-3--alarm-and-audit-triggers)
- [Task 4 — Access control without a server](#task-4--access-control-without-a-server)
- [Task 5 — Trigger timing stretcher](#task-5--trigger-timing-stretcher)
- [Results and Evidence](#results-and-evidence)
- [Reflection](#reflection)

## Learning Goals

By the end of this module, I can:

1. Define entity, referential, and domain integrity using SQLite constraints,
   including `NOT NULL`, `UNIQUE`, `CHECK`, primary/foreign keys, and `STRICT`.
2. Derive a column in SQLite with a generated column.
3. Use triggers to create alarms and audit actual value changes.
4. Make ingestion replay-safe with `UPSERT` and test that a replay does not
   duplicate keys or create false audit events.
5. Explain embedded access controls and compare them with server-side roles
   and grants.

## Story — Trusting the Edge

After an internet outage interrupted telemetry delivery, Wittkamp keeps
machine readings on a local SQLite edge gateway. There is no separate
database administrator or backend to repair invalid records, so the database
itself must protect the data. A `CHECK` rejects impossible values, a trigger
creates alarms as readings arrive, and `UPSERT` makes a replay safe.

## Setup

From the repository root in PowerShell, create or rebuild the ignored
development database and load the starter schema:

```powershell
Get-Content -Raw Module04\setup.sql | sqlite3 Module04\edge.db
```

`setup.sql` creates `STRICT` sensor and reading tables, checks and keys, a
virtual `energy_j` generated column, an alarm table, an audit table, both
triggers, and the `machine_health` reporting view. The setup connection turns
foreign-key checking on. SQLite foreign-key enforcement is per connection
and defaults to off, so applications such as [ingest.py](./ingest.py) must
enable it themselves.

The database file is intentionally ignored by Git and can be rebuilt with the
command above.

## Task A — Study integrity layers

An unconstrained table accepts all three invalid examples:

```sql
CREATE TABLE t(sensor_id INTEGER, metric TEXT, value REAL);
INSERT INTO t VALUES
  (1,'temp_c',9000),
  (1,'temp_c','hot'),
  (2,'bogus',-500);
SELECT * FROM t;
```

The solution is to enforce rules at the data boundary:

| Layer | Integrity question | Example mechanism |
|---|---|---|
| Entity | Is each row identifiable and complete? | `PRIMARY KEY`, `NOT NULL`, `UNIQUE` |
| Referential | Does a relationship point to an existing row? | `FOREIGN KEY` |
| Domain / semantic | Is a value of an allowed type and range? | `STRICT`, `CHECK`, generated values, triggers |

`CHECK` is evaluated for the row and cannot by itself enforce a relationship
to another table or row; that is the foreign key's job. A `CHECK` that
evaluates to `NULL` passes in SQLite, so pair checks with `NOT NULL` when
missing values are invalid. The actual `reading.value` column is `NOT NULL`;
its `CHECK` therefore does not admit a null value.

A `STRICT` table rejects text such as `'hot'` in a `REAL` column. A
numeric-looking value such as `'41.5'` may be losslessly converted to a real
number; `STRICT` is not a sensor-calibration check. Likewise, a plausible
`41.5` can still be stale or attributed to the wrong sensor. Those rules need
context, calibration, or traceability checks beyond the declared domain.

Detailed insert tests, `NULL` behavior, and the integrity-layer table are in
[integrity-notes.md](./integrity-notes.md) and
[constraint-evidence.md](./constraint-evidence.md).

## Task B — Share and discuss

Discussion-ready answers:

- The most surprising result is that an unconstrained SQLite table accepted
  `9000` as a temperature, `'hot'` in a numeric column, and an unknown metric.
- The `NULL` case is easy to miss: a `CHECK` passes when its expression is
  unknown, so a separate `NOT NULL` is needed.
- A composite `UNIQUE(machine_id, metric)` prevents a duplicate natural key;
  a `FOREIGN KEY` prevents a reading from referring to a missing sensor.
- Foreign keys must be enabled on each connection. A client that forgets the
  pragma can write orphan rows unless the application or its connection setup
  makes enforcement reliable.
- A trigger is appropriate for a cross-write side effect such as an audit row;
  a row-level `CHECK` cannot express that operation.

The evidence and prepared points are recorded in
[integrity-notes.md](./integrity-notes.md). The live read-out and exchange
with another pod are an in-class activity and cannot be truthfully claimed
as completed by a repository-only run.

## Task 1 — Prove the constraints

The valid inserts are:

```sql
INSERT INTO sensor VALUES
  (1,'cnc-01','temp_c','degC'),
  (2,'cnc-01','vib_rms','mm/s');

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00',41.5,1);
```

The reading's generated `energy_j` is `41.5 * 1 = 41.5`. The invalid
temperature, strict-type violation, missing sensor, and duplicate
machine/metric are rejected by the database. Their tested SQLite errors and
the generated-column result are in [constraint-evidence.md](./constraint-evidence.md):

| Test | Rejected by | Result |
|---|---|---|
| Temperature `9000` | `CHECK` domain constraint | `CHECK constraint failed` |
| Text `'hot'` in `REAL` | `STRICT` typing | `cannot store TEXT value in REAL column` |
| `sensor_id = 99` | Foreign key, with enforcement enabled | `FOREIGN KEY constraint failed` |
| Duplicate `(machine_id, metric)` | `UNIQUE` entity key | `UNIQUE constraint failed` |
| Missing `value` | `NOT NULL` | `NOT NULL constraint failed` |

Exact full error text and SQL are preserved in
[constraint-evidence.md](./constraint-evidence.md).

## Task 2 — Idempotent ingestion with UPSERT

The natural key `(sensor_id, ts)` has a unique index. Repeated rows update
that key rather than create a duplicate. Run the provided CSV twice:

```powershell
uv run python Module04\ingest.py Module04\readings.csv
uv run python Module04\ingest.py Module04\readings.csv
```

Each run reported 3 input rows and 3 stored reading rows. The final row count
remained 3 after the replay; the proof is in
[ingest-results.txt](./ingest-results.txt). `ingest.py` uses bound values,
`executemany`, `ON CONFLICT(sensor_id, ts) DO UPDATE`, and turns on foreign
keys for its connection.

## Task 3 — Alarm and audit triggers

The schema defines:

- `trg_vib_alarm`: after a vibration reading greater than `2.0` is inserted,
  add an alarm record.
- `trg_reading_audit`: after a reading value actually changes, record its old
  and new values.

The audit trigger includes `WHEN NEW.value IS NOT OLD.value`. This matters
because replaying an unchanged CSV row still executes the UPSERT's update
branch; without the guard, replays would create false audit events. The two
ingestion runs produced no audit records. The test in
[trigger-test.sql](./trigger-test.sql) then inserted a vibration of `2.7`
(alarm) and changed it to `1.4` (one audit row, `2.7 → 1.4`). Captured output
is in [trigger-run.txt](./trigger-run.txt).

The 10,000-row benchmark runs three repetitions per condition. The latest
Windows run measured:

| Ingest | Median | Range |
|---|---:|---:|
| Without alarm trigger | 25.3 ms | 23.8–42.6 ms |
| With alarm trigger | 68.9 ms | 53.8–145.5 ms |

Here the trigger path was about 2.72× the median time (an extra 43.6 ms).
These are local measurements, not universal costs. The raw output is
[trigger-benchmark.txt](./trigger-benchmark.txt), and the benchmark is
[trigger_benchmark.py](./trigger_benchmark.py).

## Task 4 — Access control without a server

SQLite has no server users, roles, or `GRANT`; this schema creates
`machine_health` as a safer reporting surface:

```sql
SELECT * FROM machine_health ORDER BY machine_id, metric;
```

For connection-level access, use a read-only URI:

```powershell
sqlite3 "file:Module04/edge.db?mode=ro" "SELECT COUNT(*) FROM reading;"
sqlite3 "file:Module04/edge.db?mode=ro" "DELETE FROM reading;"
```

On this Windows run, the query returned 4 readings and the attempted delete
failed with `attempt to write a readonly database`. The Windows file-level
test with `attrib +R` also rejected a create-table write; the attribute was
restored using `attrib -R`. The commands and outputs are in
[access-control.md](./access-control.md).

With PostgreSQL, an administrator could grant a report role `SELECT` on the
view while denying direct access to operational tables. File permissions are
reasonable for a local single-user database because the operating system
controls who can open the file. They are not tenant authorization for a
multi-tenant web app: many requests share the same application identity, so
file permissions cannot distinguish tenants. Server roles, row-level
security, and application authorization are needed for that boundary.

## Task 5 — Trigger timing stretcher

[trigger-timing.sql](./trigger-timing.sql) writes visibility counts from
inside a `BEFORE INSERT` and an `AFTER INSERT` trigger, then rolls back both
probe inserts and restores the production alarm trigger.

| Trigger | Can the trigger query the new reading? |
|---|---:|
| `BEFORE INSERT` | No — count `0` |
| `AFTER INSERT` | Yes — count `1` |

The experiment leaves no probe table or test reading behind. `AFTER` is the
right default for the alarm: the alarm is a side effect of a reading that has
been inserted. The captured run is
[trigger-timing-run.txt](./trigger-timing-run.txt); a short interpretation is
in [trigger-timing.txt](./trigger-timing.txt).

## Results and Evidence

| Requirement | Evidence |
|---|---|
| Integrity study and pod discussion preparation | [integrity-notes.md](./integrity-notes.md) |
| Schema, constraints, generated column | [setup.sql](./setup.sql) |
| Exact rejected-insert errors and generated value | [constraint-evidence.md](./constraint-evidence.md) |
| Idempotent double-run CSV ingestion | [ingest.py](./ingest.py), [readings.csv](./readings.csv), [ingest-results.txt](./ingest-results.txt) |
| Alarm and changed-value audit output | [trigger-test.sql](./trigger-test.sql), [trigger-run.txt](./trigger-run.txt) |
| 10,000-row trigger-cost benchmark | [trigger_benchmark.py](./trigger_benchmark.py), [trigger-benchmark.txt](./trigger-benchmark.txt) |
| View, read-only URI, and Windows file access | [access-control.md](./access-control.md) |
| `BEFORE`/`AFTER` stretcher | [trigger-timing.sql](./trigger-timing.sql), [trigger-timing-run.txt](./trigger-timing-run.txt), [trigger-timing.txt](./trigger-timing.txt) |
| Reflection | [Reflection 4](../Reflections/ref04.md) |

Generated `edge.db` is ignored and reproducible from `setup.sql`. The
in-person pod share remains for the learner to do.

## Reflection

See [Reflection 4](../Reflections/ref04.md) for what was learned, difficulties,
peer discussion, and verification of generated SQL.

## Summary

Module 4 uses SQLite constraints, UPSERT, triggers, and read-only access to protect edge data and record alarms reliably.
