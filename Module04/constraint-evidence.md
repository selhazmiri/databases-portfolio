# Constraint evidence

The statements below were run against `edge.db` with `PRAGMA foreign_keys = ON;`.
The inserts marked rejected failed, and the CLI reported the exact errors shown.

## Valid inserts and generated value

```sql
INSERT INTO sensor VALUES (1,'cnc-01','temp_c','degC'), (2,'cnc-01','vib_rms','mm/s');
INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (1,'2026-03-01 08:00:00', 41.5, 1);
SELECT reading_id, sensor_id, ts, value, interval_s, energy_j
FROM reading
WHERE reading_id = 1;
```

```text
reading_id  sensor_id          ts           value  interval_s  energy_j
----------  ---------  -------------------  -----  ----------  --------
         1          1  2026-03-01 08:00:00   41.5           1      41.5
```

## Replay-safe ingest

The `(sensor_id, ts)` unique index makes the reading key unique. Replaying a
corrected value updates the existing row rather than adding a duplicate:

```sql
CREATE UNIQUE INDEX ux_reading_sensor_ts ON reading(sensor_id, ts);

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00', 41.7, 1)
ON CONFLICT(sensor_id, ts) DO UPDATE SET value = excluded.value;

SELECT sensor_id, ts, value
FROM reading
WHERE sensor_id = 1;
```

```text
sensor_id          ts           value
---------  -------------------  -----
        1  2026-03-01 08:00:00   41.7
```

There is exactly one row for that key. The virtual `energy_j` also reflects
the corrected value (`41.7 * 1 = 41.7`).

```sql
SELECT COUNT(*) AS rows_for_key
FROM reading
WHERE sensor_id = 1 AND ts = '2026-03-01 08:00:00';
```

```text
rows_for_key
------------
           1
```

## Trigger evidence

The alarm trigger inserts an alarm after a vibration reading above `2.0`
mm/s. The audit trigger records changes to a reading's `value`.

```sql
CREATE TABLE alarm(
    alarm_id  INTEGER PRIMARY KEY,
    sensor_id INTEGER NOT NULL REFERENCES sensor(sensor_id),
    ts        TEXT NOT NULL,
    value     REAL NOT NULL,
    reason    TEXT NOT NULL
) STRICT;

CREATE TABLE audit(
    audit_id  INTEGER PRIMARY KEY,
    reading_id INTEGER NOT NULL,
    old_value REAL,
    new_value REAL,
    changed_at TEXT NOT NULL DEFAULT (datetime('now'))
) STRICT;

CREATE TRIGGER trg_vib_alarm
AFTER INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO alarm(sensor_id, ts, value, reason)
    VALUES (NEW.sensor_id, NEW.ts, NEW.value, 'vibration over 2.0 mm/s');
END;

CREATE TRIGGER trg_reading_audit
AFTER UPDATE OF value ON reading
FOR EACH ROW
WHEN NEW.value IS NOT OLD.value
BEGIN
    INSERT INTO audit(reading_id, old_value, new_value)
    VALUES (NEW.reading_id, OLD.value, NEW.value);
END;
```

Inserting vibration readings above `2.0` raised alarms. Updating the
`09:00:00` reading from `2.7` to `1.4` produced an audit record. Replaying
unchanged CSV rows did not produce audit rows because of the `WHEN` clause:

```sql
UPDATE reading
SET value = 1.4
WHERE sensor_id = 2 AND ts = '2026-03-01 09:00:00';
```

```text
alarm_id  sensor_id          ts           value          reason
--------  ---------  -------------------  -----  -----------------------
       1          2  2026-03-01 08:01:00    2.5  vibration over 2.0 mm/s
       2          2  2026-03-01 09:00:00    2.7  vibration over 2.0 mm/s

audit_id  reading_id  old_value  new_value      changed_at
--------  ----------  ---------  ---------  -------------------
       1           4        2.7        1.4  2026-12-03 08:04:50
```

The final reading value is `1.4`; its virtual `energy_j` is also `1.4`.

## Task 5: BEFORE vs AFTER alarm timing

To observe trigger timing, the alarm trigger was temporarily changed to
`BEFORE INSERT`. A probe recorded whether the new `(sensor_id, ts)` reading
was already visible during the trigger. The same test was repeated with
`AFTER INSERT`:

```text
timing  sensor_id          ts           reading_visible
------  ---------  -------------------  ---------------
BEFORE          2  2026-03-01 10:00:00                0
AFTER           2  2026-03-01 10:01:00                1
```

Both versions could insert an alarm using `NEW` values, but the `BEFORE`
trigger ran before the new reading was queryable; the `AFTER` trigger ran
after it was visible. The test was rolled back: no probe table, test readings,
or test alarms remain, and `trg_vib_alarm` is restored to `AFTER INSERT`.

`AFTER` is the right default for this alarm because it is a side effect of a
reading that has actually been inserted. It makes that ordering explicit and
avoids treating a not-yet-stored row as an accepted reading. `BEFORE` is more
appropriate when a rule must reject or validate a write before it proceeds.

## Read-only access and safe reporting view

SQLite has no `GRANT` statement, so expose only the report fields through a
view:

```sql
CREATE VIEW machine_health AS
SELECT s.machine_id, s.metric, MAX(r.value) AS peak, COUNT(*) AS n
FROM sensor s
JOIN reading r USING(sensor_id)
GROUP BY s.machine_id, s.metric;

SELECT * FROM machine_health ORDER BY machine_id, metric;
```

```text
machine_id  metric   peak  n
----------  -------  ----  -
cnc-01      temp_c   41.7  2
cnc-01      vib_rms   2.5  2
```

On POSIX systems, the requested file-permission demonstration is:

```sh
chmod 444 Module04/edge.db
sqlite3 "file:Module04/edge.db?mode=ro" "SELECT COUNT(*) FROM reading;"
sqlite3 "file:Module04/edge.db?mode=ro" "DELETE FROM reading;"
chmod 644 Module04/edge.db
```

This workspace is Windows, so `chmod` was not run. Its file-level equivalent
was tested with the Windows read-only attribute; write access was restored
afterward:

```powershell
attrib +R Module04\edge.db
sqlite3 Module04\edge.db "CREATE TABLE permission_probe(id INTEGER);"
attrib -R Module04\edge.db
```

```text
Windows read-only attribute: True
write_exit=1
Error in 3rd command line argument: attempt to write a readonly database
IsReadOnly: False
```

Connection-level read-only mode was also tested:

```sh
sqlite3 "file:Module04/edge.db?mode=ro" "SELECT COUNT(*) AS reading_count FROM reading;"
sqlite3 "file:Module04/edge.db?mode=ro" "DELETE FROM reading;"
```

```text
reading_count
-------------
4
Error in 3rd command line argument: attempt to write a readonly database
```

With PostgreSQL, a server administrator would grant a report role `SELECT` on
the view and revoke access to underlying tables; clients connect through the
server rather than opening the database file. File permissions are acceptable
for this local, single-user embedded database because the operating system
controls who can open the file. They are not sufficient for a multi-tenant web
app: all requests commonly share the app's database identity, so file access
cannot distinguish tenants, and tenant isolation must be enforced by database
roles/row-level security and application authorization.

## Rejected inserts

### Domain `CHECK`: impossible temperature

```sql
INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (1,'2026-03-01 08:00:01', 9000, 1);
```

```text
Error near line 5: CHECK constraint failed: value >= -273.15 AND value <= 5000
```

### `STRICT` type: text supplied for a `REAL`

```sql
INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (1,'2026-03-01 08:00:02', 'hot', 1);
```

```text
Error near line 7: cannot store TEXT value in REAL column reading.value
```

### Referential integrity: missing sensor

```sql
INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (99,'2026-03-01 08:00:03', 40, 1);
```

```text
Error near line 9: FOREIGN KEY constraint failed
```

### Entity integrity: duplicate machine and metric

```sql
INSERT INTO sensor VALUES (3,'cnc-01','temp_c','degC');
```

```text
Error near line 11: UNIQUE constraint failed: sensor.machine_id, sensor.metric
```

### Domain metric and `NOT NULL`

The allowed metric list rejects an unknown metric:

```sql
INSERT INTO sensor VALUES (3,'cnc-02','bogus','?');
```

```text
CHECK constraint failed: metric IN ('temp_c','vib_rms','spindle_load')
```

`reading.value` is separately `NOT NULL`, so a missing value fails before it
can be treated as a valid physical reading:

```sql
INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:04',NULL,1);
```

```text
NOT NULL constraint failed: reading.value
```

By contrast, a stand-alone check evaluates to unknown for `NULL` and passes:

```sql
CREATE TABLE null_check(x REAL CHECK(x > 0)) STRICT;
INSERT INTO null_check VALUES (NULL);
SELECT x FROM null_check;
```

```text
x
```

The result contains one row with a `NULL` value. Add `NOT NULL` when
`NULL` is not valid.
