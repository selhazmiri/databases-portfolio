# Kortmann storage decision record

**Decision owner:** Database engineering  
**Scope:** Machine ingest, reporting, vendor metadata, dashboard session state  
**Status:** Evidence-based draft; key-value numbers may vary by platform

| Workload | Engine | Why | Evidence | Cost accepted | What breaks if stale/missing? |
|---|---|---|---|---|---|
| Month-end report over two years | Parquet + DuckDB | Columnar scan processes only needed columns and avoids operational report contention | Module 6a: dashboard SQLite median 4033.0 ms vs DuckDB 27.6 ms (146x); monthly 3189.1 vs 84.8 ms (37.6x); Parquet 2.40 MB Snappy reference / 1,439,670-byte Zstd refresh | Nightly verified export and reporting lag | Report is unavailable or shows the last complete snapshot; display snapshot timestamp |
| Sensor/job ingest every 30 seconds; crash must not lose committed rows | SQLite | Local ACID transactions, constraints, and replay-safe unique key/UPSERT keep the edge writer independent of the network | Module 4: three CSV keys ingested twice still produced three reading rows; foreign key, `STRICT`, range check, and generated column verified | Single-writer contention and local backup responsibility; batch transactions sensibly | Uncommitted batch can be lost on crash; committed local rows survive the stated ACID model, subject to storage reliability and backups |
| Vendor metadata with evolving fields | SQLite JSON column | `json_valid` checks JSON shape while JSON fields evolve without a column migration; expression index supports the tested vendor filter | Module 6b: 1,000 JSON rows; `json_extract(meta,'$.vendor')` uses `ix_device_vendor`; equivalent `->>` query scans; both return 334 matches | JSON paths are less typed; queries and indexes must use matching expressions | Missing/corrupt metadata affects vendor-specific screens; validate import and preserve the last valid document |
| Dashboard session state by key | `shelve` for disposable local single-process cache; SQLite if durability or querying matters | This is one-key get/set, but session data may need transactions and inspection | Module 6b: 20,000 sets/gets: shelve 18.506/0.482 s; SQLite 0.079/4.115 s; backend and loop dependent | `shelve` is local and backend-dependent; SQLite has more overhead for per-row Python lookup but supports SQL, transactions, and constraints | Lost cache means users may need to restore filters or sign in again; it must not be the source of truth |
| Concurrent users on a network (optional) | PostgreSQL server | Centralized multi-client access, server roles, and transaction coordination | Shared-server exercise not run; local fallback showed writer B receives `database is locked` while writer A holds `BEGIN IMMEDIATE` | Server/network uptime, credentials, operational monitoring | Network/server outage interrupts all remote clients |

## Final choice if Kortmann could run only one engine

Choose **SQLite** as the single source-of-truth engine because ingest is
continuous and must keep working at the machine edge without the network.
The first compromise is month-end reporting: the measured aggregate would be
orders of magnitude slower than DuckDB and would compete for local database
resources. If report latency or concurrent remote access becomes a hard
requirement, add DuckDB/Parquet as a derived reporting copy and PostgreSQL
only when centralized multi-client access is required.

## Defence notes

These are written answers to the review questions; no live pod exchange was
recorded.

- **Which row has no measurement?** The shared PostgreSQL row has no live
  server measurement; it cites the local SQLite two-writer fallback. The
  report and JSON rows have local measurements.
- **Where is data duplicated, and who updates it?** Parquet duplicates
  report-ready values; the scheduled refresh process owns regeneration and
  validation. JSON is stored alongside relational identifiers rather than
  copied into a separate document service.
- **What breaks if two people write at once?** SQLite serializes writes; a
  competing write can wait or fail with `database is locked`. Use short
  transactions, retry policy, and a server if measured concurrent-writer
  demand requires it.
- **Why a database rather than spreadsheets?** Constraints, unique keys,
  foreign keys, atomic transactions, parameterized queries, and reproducible
  SQL make concurrent and repeatable updates safer than manual spreadsheet
  edits.

### Change after defence

No peer defence was performed, so no peer-driven row change is claimed. The
single-engine decision remains SQLite, with a reporting-latency compromise
explicitly accepted.
