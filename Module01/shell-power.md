# SQLite Shell Power Moves

The following commands use the generated telemetry CSV and a throwaway
database. Run them from the repository root in an environment with the
`sqlite3` shell. Use a fresh database for a first run; remove or rename the
backup and compacted files before repeating the backup/compaction steps.

```text
sqlite3 Module01/power.db
```

At the shell prompt:

```sql
DROP TABLE IF EXISTS readings;
CREATE TABLE readings(
    ts TEXT,
    machine TEXT,
    temp_c REAL,
    vib_rms REAL,
    spindle_load REAL
);
.mode csv
.import --skip 1 Module01/telemetry.csv readings
.read Module01/queries.sql
.mode json
SELECT machine, COUNT(*) AS n FROM readings GROUP BY machine;
.mode markdown
SELECT machine, MAX(vib_rms) AS peak FROM readings GROUP BY machine;
.mode json
.once Module01/result.json
SELECT machine, COUNT(*) AS n FROM readings GROUP BY machine;
.backup Module01/backup.db
VACUUM INTO 'Module01/compact.db';
ATTACH 'Module01/telemetry.db' AS telemetry;
SELECT COUNT(*) FROM telemetry.readings;
DETACH DATABASE telemetry;
.quit
```

`.mode` changes output formatting, `.once` sends one result to a file,
`.backup` creates a consistent copy, and `VACUUM INTO` writes a compacted
database. Compare backup and compacted file sizes only after running the
commands; differences depend on the database's free pages and journal state.
In this generated dataset, the source, backup, and compacted file were all
10,526,720 bytes: there were no free pages to reclaim. The query sent through
`.once` is saved as [power-verified-result.json](./power-verified-result.json).
The generated database artifacts remain ignored by Git.
