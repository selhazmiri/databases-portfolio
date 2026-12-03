# Module 1 — Introduction & Local-First Foundations

[Back to the portfolio](../README.md) | [Reflection 1](../Reflections/ref01.md)

This module introduces the course workflow and uses reproducible CNC telemetry
to compare embedded databases with client/server databases, practice SQLite,
and verify a generated SQL query.

## Table of Contents

- [Learning Goals](#learning-goals)
- [Task 1 — Course, portfolio, and project story](#task-1--course-portfolio-and-project-story)
- [Task 2 — Git and Markdown in the pod](#task-2--git-and-markdown-in-the-pod)
- [Task 3 — Reproducible toolchain with uv](#task-3--reproducible-toolchain-with-uv)
- [Task 4 — SQLite shell and database shapes](#task-4--sqlite-shell-and-database-shapes)
- [Task 5 — SQL Island](#task-5--sql-island)
- [Task 6 — Generate, load, and query telemetry](#task-6--generate-load-and-query-telemetry)
- [Task 7 — Generate and verify SQL](#task-7--generate-and-verify-sql)
- [Task 8 — Publish data with Datasette](#task-8--publish-data-with-datasette-stretcher)
- [Task 9 — SQLite shell power moves](#task-9--sqlite-shell-power-moves-optional)
- [Task 10 — Datasette filters and JSON API](#task-10--datasette-filters-and-json-api-optional)
- [Task 11 — Datasette Lite and sqlite-utils](#task-11--datasette-lite-and-sqlite-utils-optional)
- [Portfolio evidence and remaining personal actions](#portfolio-evidence-and-remaining-personal-actions)
- [Reflection](#reflection)

## Learning Goals

By the end of this module, I can:

1. Explain the course's challenge-/project-based learning approach, portfolio
   assessment, and the evolving expectations of a first-time course.
2. Set up a personal portfolio with a clean history and a `.gitignore` that
   excludes local databases and secrets.
3. Reproduce the course toolchain with `uv`, a pinned Python version, and
   locked packages.
4. Explain the difference between embedded and client/server databases using
   the workload and measurements in this module.
5. Load real rows into SQLite and query them from Python with bound parameters.
6. Test, profile, and challenge an LLM-generated query before trusting it.

## Task 1 — Course, portfolio, and project story

### Course approach

The course uses challenge-/project-based learning: students work toward
learning goals through practical tasks, collaborate in task pods, and keep
evidence in a portfolio. The portfolio, project work, and reflections are used
to show learning. Since this is a first-time course, the tasks and assessment
bar can evolve; the stable contract is to demonstrate the learning goals and
record evidence and reflections as the work progresses.

### Local-first story and database choice

Wittkamp Zerspanung GmbH wants to monitor three CNC machines. Plant manager
Kai Lehmann asks how many readings the system creates and who needs to read
them. The reproducible workload here has 172,800 rows over two days, or
86,400 per day, with one local dashboard and a weekly report as the intended
readers. SQLite stores this data in one local file and needs no separate
database server. The decision is not that a server is always wrong: use one
when measured requirements such as concurrent remote writers, shared access,
or centralized administration justify its operational cost.

| Shape | Example | Benefit | Cost / trade-off |
|---|---|---|---|
| Embedded | SQLite, DuckDB | Local file, no database service to deploy, works offline | SQLite serializes writers; sharing across machines needs another design |
| Client/server | PostgreSQL, MySQL | Many clients can share a centrally managed database | Adds a service, network, credentials, backups, and operational failure modes |

This dataset does not establish a cloud price. A cloud cost estimate would
need a named provider, retention period, compute/storage tier, network use,
and backup requirements. The local-first solution avoids a recurring
database-service bill for this single-node workload.

The story is also recorded in [story-seed.md](./story-seed.md).

## Task 2 — Git and Markdown in the pod

This repository is the personal portfolio. The project `.gitignore` excludes
virtual environments, databases, generated telemetry CSVs, Python caches,
and environment files. The module pages link to each other and to the
reflection pages.

| Pod member | Portfolio |
|---|---|
| Sara El Hazmiri | [selhazmiri](https://github.com/selhazmiri) |
| Louay | [louayXO](https://github.com/louayXO) |
| Favour Atem | [Favouratem](https://github.com/Favouratem) |
| John Manu Opoku | [Database Portfolio](https://github.com/natureblackmore-20/Database_Protfolio) |

Useful local checks:

```powershell
git status --short
git log --oneline -5
git check-ignore Module01\telemetry.db Module01\telemetry.csv
```

Creating the repository from the course template, setting its visibility,
adding the instructor as a collaborator, and recording real pod role
assignments require the account owner. They are listed as personal actions
under [Portfolio evidence](#portfolio-evidence-and-remaining-personal-actions).

## Task 3 — Reproducible toolchain with uv

The repository pins Python in [`.python-version`](../.python-version), and
[`pyproject.toml`](../pyproject.toml) plus [`uv.lock`](../uv.lock) define the
package environment. Run the verification script with:

```powershell
uv run uv-check.py
```

The checked-in output is [uv-check-output.txt](./uv-check-output.txt). The
run used Python 3.14.9 and reported:

| Component | Version |
|---|---:|
| Python | 3.14.9 |
| SQLite library | 3.53.1 |
| DuckDB | 2.0.0 |
| Datasette | 0.65.5 |
| sqlite-utils | 4.2.1 |
| Pydantic | 2.14.1 |
| SQLAlchemy | 2.1.5 |

The SQLite shell is also installed locally; `sqlite3 --version` reported
3.53.4.

## Task 4 — SQLite shell and database shapes

The SQLite shell separates its own dot-commands from SQL:

| Dot-command | SQL |
|---|---|
| Starts with `.` and is handled by the shell | SQL statements are handled by SQLite and normally end in `;` |
| Examples: `.tables`, `.schema`, `.timer`, `.dump`, `.quit` | Examples: `CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE` |
| Controls shell display, inspection, or output | Defines and queries database data |

The sample table contains vibration readings for `cnc-01` and `cnc-02`; the
grouped query returns the maximum vibration for each machine. The reproducible
shell capture and database dump are [shell-tour.txt](./shell-tour.txt) and
[tour.sql](./tour.sql). The most useful command in this exercise is
`.schema`: it shows the table definition without requiring a separate
description of how the table was created.

## Task 5 — SQL Island

The written answers are in [sql-island.md](./sql-island.md). The solutions
describe how `SELECT`, `WHERE`, ordering, joins, and aggregates answer
questions over tables. Playing the browser game and capturing a screenshot
are personal evidence that cannot be reproduced from the repository alone;
see the evidence checklist below.

## Task 6 — Generate, load, and query telemetry

Rebuild the dataset from the repository root:

```powershell
uv run python Module01\generate_telemetry.py
uv run python Module01\load_telemetry.py
```

[`generate_telemetry.py`](./generate_telemetry.py) creates two days of
deterministic readings, sampled every three seconds for three machines.
[`load_telemetry.py`](./load_telemetry.py) creates the SQLite table and loads
the CSV with `executemany`. The database and generated CSV are ignored by Git;
both can be recreated from these scripts.

The three requested queries are:

```sql
SELECT machine, COUNT(*) AS n
FROM readings
GROUP BY machine
ORDER BY machine;

SELECT machine, MAX(vib_rms) AS peak_vib
FROM readings
GROUP BY machine
ORDER BY machine;

SELECT COUNT(*)
FROM readings
WHERE vib_rms > ?;
```

Bind `2.0` as the final query's parameter. Results from the local run:

| Check | Result |
|---|---|
| Total rows | 172,800 |
| Rows per machine | 57,600 each |
| Peak vibration (`cnc-01`) | 2.398 mm/s |
| Peak vibration (`cnc-02`) | 3.168 mm/s |
| Peak vibration (`cnc-03`) | 2.550 mm/s |
| Rows above 2.0 mm/s | 11,714 |
| SQLite file | 10,526,720 bytes (10.04 MiB) |

The same row count, machine counts, and peak values can be checked with the
queries above. A local SQLite file has no database-service charge; an exact
cloud price cannot be stated without a provider and deployment configuration.
Run `uv run python Module01\telemetry_report.py` to reproduce the result
tables, query plan, and comparison with the intentionally incorrect `LIKE`
filter.

## Task 7 — Generate and verify SQL

Example prompt for the LLM task:

> Given `readings(ts TEXT, machine TEXT, temp_c REAL, vib_rms REAL,
> spindle_load REAL)`, return each machine's average spindle load for
> readings taken after 18:00. Order by average load descending.

Verified query:

```sql
SELECT machine,
       AVG(spindle_load) AS avg_load,
       COUNT(*) AS reading_count
FROM readings
WHERE time(ts) > ?
GROUP BY machine
ORDER BY avg_load DESC;
```

Bind `"18:00:00"` to the placeholder. `ts` is stored in ISO-like
`YYYY-MM-DD HH:MM:SS` format, so SQLite's `time()` extracts the time of day.
The strict `>` condition excludes a reading exactly at 18:00:00. The output
contains 14,398 evening readings per machine across the two sampled days:

| Machine | Average spindle load | Rows |
|---|---:|---:|
| cnc-03 | 60.434 | 14,398 |
| cnc-01 | 60.368 | 14,398 |
| cnc-02 | 60.357 | 14,398 |

The reference query gets the strict time predicate, grouping, and descending
order right for the stated “after 18:00” question. I verified the result
against the stored schema and counts; the scan plan and `LIKE` comparison
show why query output must be checked rather than accepted by appearance.
`EXPLAIN QUERY PLAN` reports `SCAN readings`, followed by temporary B-trees
for grouping and ordering. That is expected because the table has no index
for this time-of-day expression. A tempting but incorrect replacement such
as `ts LIKE '%18%'` matches the text representation rather than the
time-of-day boundary; this test returns 6,034 rows per machine rather than
the correct 14,398. It matches minutes or seconds containing `18` as well.
The explicit `time(ts) >= ?` predicate states and tests the intended
boundary.

The saved local timings are in [telemetry-results.txt](./telemetry-results.txt):
machine counts 192.112 ms, peak vibration 165.141 ms, alarm count 33.315 ms,
and the overnight query 71.485 ms. These are one-run measurements, not
portable performance guarantees; run them again before comparing hardware or
database changes.

## Task 8 — Publish data with Datasette (stretcher)

Launch the local database with:

```powershell
uv run datasette Module01\telemetry.db --host 127.0.0.1 --port 8001
```

Browse the table at
`http://127.0.0.1:8001/telemetry/readings`, filter to `cnc-02`, and export the
filtered table as CSV. Datasette serves an equivalent CSV endpoint at
`http://127.0.0.1:8001/telemetry/readings.csv?machine=cnc-02`. The exported
sample page is [cnc-02.csv](./cnc-02.csv) (100 rows, the default page size).
The table, CSV, facet, and JSON endpoints were verified locally. See
[datasette.md](./datasette.md) for the actual SQL JSON API URL and the
version-specific query-page limitation. A browser screenshot is still a
personal evidence item.

## Task 9 — SQLite shell power moves (optional)

The solution commands are recorded in [shell-power.md](./shell-power.md):
CSV import, replaying SQL from a file, JSON/Markdown output modes, backups,
compaction with `VACUUM INTO`, and attaching another database. Use the
throwaway database for destructive practice, not the source telemetry
database. The imported data contained 172,800 rows; the backup and compacted
files were each 10,526,720 bytes. The `.once` result is
[power-verified-result.json](./power-verified-result.json).

## Task 10 — Datasette filters and JSON API (optional)

Use the table filter `?machine=cnc-02`, a facet such as
`?_facet=machine`, and the tested `/telemetry.json?sql=...` endpoint for
custom SQL. A small table response is available from
`/telemetry/readings.json?_size=5`. The example URLs and version-specific
query-page result are in [datasette.md](./datasette.md).

## Task 11 — Datasette Lite and sqlite-utils (optional)

The terminal pipeline and comparison are in [toolbox.md](./toolbox.md).
`sqlite-utils` can import the generated CSV, inspect the schema, return CSV
rows, enable full-text search, and search machine names. Datasette Lite can
run a query in the browser without a local installation. A Datasette Lite
screenshot is personal evidence and is not represented as captured here.

## Portfolio evidence and remaining personal actions

| Requirement | Evidence / status |
|---|---|
| Learning goals and solutions for all 11 tasks | This README |
| Project story | [story-seed.md](./story-seed.md) |
| Git ignore rules and Python/package lock | [`.gitignore`](../.gitignore), [`.python-version`](../.python-version), [pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock) |
| Toolchain verification | [uv-check-output.txt](./uv-check-output.txt) |
| SQLite shell tour and dump | [shell-tour.txt](./shell-tour.txt), [tour.sql](./tour.sql) |
| Telemetry generation and ingestion | [generate_telemetry.py](./generate_telemetry.py), [load_telemetry.py](./load_telemetry.py); regenerate the ignored CSV/database as needed |
| SQL Island answers | [sql-island.md](./sql-island.md) |
| Datasette, shell, and tool comparisons | [datasette.md](./datasette.md), [shell-power.md](./shell-power.md), [toolbox.md](./toolbox.md) |
| Repository visibility and instructor access | Account-owner action: confirm repository visibility and add the instructor as collaborator |
| Pod work and evidence | Account-owner action: confirm pod roles, commit history, and capture the requested browser-game/Datasette screenshots |
| Reflection | [Reflection 1](../Reflections/ref01.md) |

## Reflection

Use [Reflection 1](../Reflections/ref01.md) to record what was learned, what
was difficult, what evidence supports the conclusions, and how any generated
SQL was checked. The core rule is: run the query, inspect its plan, test its
edge cases, and only then trust the result.

## Summary

Module 1 introduces the portfolio and local-first databases, then uses reproducible telemetry to practise SQLite and verify SQL results.
