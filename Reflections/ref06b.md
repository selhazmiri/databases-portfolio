# Reflection — Module 6b: Polyglot Persistence

## Take-away

A storage choice should follow the access pattern and its measured boundary.
SQLite fits local transactions and constraints, DuckDB fits large analytical
scans, JSON columns fit evolving metadata with deliberate indexes, and a
key-value store fits disposable direct lookups. The module's latest
20,000-operation run showed that neither `shelve` nor SQLite wins every
operation: `shelve` reads were faster, while SQLite's batched writes were
much faster and SQL can answer queries across sessions.

## What was good?

The JSON expression-index comparison made the planner's behavior concrete:
the exact `json_extract` expression used the index, while an equivalent
operator spelling scanned the table. The SQLite two-writer test also made
local write contention observable.

## What was difficult?

The hardest part was comparing unlike workloads without assuming that
"schemaless" means "no design." JSON still needs validation and stable paths,
and a session cache has different durability needs from operational data.

## Exploration and show stoppers

The shared PostgreSQL server exercise was not available in this environment.
I used the specified SQLite concurrency fallback instead and kept remote
server/network outage claims separate from directly observed results.

## Interaction with peers and instructors

No live pod defence was recorded. The decision record includes the questions
to use for a peer review and marks the written responses as individual
reasoning rather than a completed group discussion.

## How did you verify AI suggestions?

I ran the JSON queries and compared both `EXPLAIN QUERY PLAN` results, and ran
the key-value benchmark locally. I also ran two SQLite writer connections and
observed the second write fail while the first held its transaction.

## Help and extra work

The module evidence includes runnable JSON, concurrency, and key-value
experiments plus a workload decision record and a maintenance-planner
project-ticket candidate. The latest local key-value results were
`shelve` set/get 15.995/0.203 seconds and SQLite set/get 0.055/1.303 seconds;
these timings are platform-specific.
