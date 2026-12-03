# Kortmann storage decision record

**Decision owner:** Database engineering  
**Scope:** Machine ingest, reporting, vendor metadata, dashboard session state  
**Status:** Evidence-based draft; timings are local measurements

| Workload | Engine | Why | Evidence | Cost accepted | What breaks if stale/missing? |
|---|---|---|---|---|---|
| Month-end report over two years | Parquet + DuckDB | A columnar scan reads only the needed fields and keeps reporting off the operational writer. | Module 6a: dashboard SQLite median 2,946.5 ms vs DuckDB 31.1 ms (94.9×); monthly 2,386.0 vs 83.0 ms (28.7×). SQLite file 112,685,056 bytes; initial Parquet 2,325,330 bytes; refreshed Zstandard Parquet 1,439,663 bytes. | Nightly verified export and reporting lag. | A missing copy makes the report unavailable; a stale copy shows the last complete snapshot. Label the snapshot time and rebuild. |
| Sensor/job ingest every 30 seconds; crash must not lose committed rows | SQLite | Local ACID transactions, constraints, and replay-safe unique keys/UPSERT keep the edge writer independent of the network. | Module 4 replayed the same three input keys twice and retained three rows; foreign key, `STRICT`, range checks, and generated column were verified. | Single-writer contention and local backup responsibility; use bounded transactions. | An uncommitted transaction may be lost; committed local rows still depend on reliable storage and backups. |
| Vendor metadata with evolving fields | SQLite JSON column | `json_valid` checks the JSON document while new fields can appear without a migration; an expression index supports the tested vendor filter. | Module 6b: 1,000 JSON rows; `json_extract(meta, '$.vendor')` uses `ix_device_vendor`; `meta ->> '$.vendor'` scans; both return 334 matches. | JSON paths are less typed; queries and indexes must use matching expressions. | Missing or invalid metadata affects vendor-specific screens; validate imports and preserve the last valid document. |
| Dashboard session state by key | `shelve` for disposable single-process cache; SQLite when durability or querying matters | This is direct key lookup, but session data may require transactions and cross-session reports. | Latest Module 6b run, 20,000 sets/gets: `shelve` 15.995/0.203 s; SQLite `executemany` set and individual lookup loop 0.055/1.303 s. | `shelve` is local and backend-dependent. SQLite has more per-lookup Python overhead but supports SQL, transactions, and constraints. | Lost cache means users restore filters or sign in again; neither cache nor session preference data should be operational source of truth. |
| Concurrent users on a network (optional) | PostgreSQL server | Centralized multi-client access, roles, and transaction coordination. | Shared-server exercise not run; local fallback showed writer B receives `database is locked` while writer A holds `BEGIN IMMEDIATE`. | Server/network uptime, credentials, deployment, and monitoring. | A server/network outage interrupts remote clients. |

## Final choice if Kortmann could run only one engine

Choose **SQLite** as the single source-of-truth engine because ingest is
continuous and must keep working at the machine edge without the network.
The first compromise is month-end reporting: measured SQLite aggregates are
orders of magnitude slower than DuckDB over Parquet and compete with
operational database resources. If report latency or concurrent remote
access becomes a hard requirement, add DuckDB/Parquet as a derived reporting
copy and PostgreSQL only when centralized multi-client access is required.

## Defence notes

These are written answers to the review questions; no live pod exchange was
recorded.

- **Which row has no measurement?** The shared PostgreSQL row has no live
  server measurement; it cites the local SQLite two-writer fallback. The
  report, JSON, and key-value rows have local measurements.
- **Where is data duplicated, and who updates it?** Parquet duplicates
  report-ready values; the scheduled refresh process owns regeneration and
  validation. JSON is stored alongside relational identifiers rather than
  copied into a separate document service.
- **What breaks if two people write at once?** SQLite serializes writes; a
  competing write can wait or fail with `database is locked`. Use short
  transactions and a retry policy, and adopt a server if measured
  concurrent-writer demand requires it.
- **Why a database rather than spreadsheets?** Constraints, unique keys,
  foreign keys, atomic transactions, parameterized queries, and reproducible
  SQL make concurrent and repeatable updates safer than manual spreadsheet
  edits.

### Change after defence

No peer defence was performed, so no peer-driven row change is claimed. The
single-engine decision remains SQLite, with a reporting-latency compromise
explicitly accepted. The missing group discussion is an environment
limitation, not an invented result.
