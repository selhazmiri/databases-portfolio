# Reflection 4

## Take-away

Integrity rules belong at the database boundary whenever possible. MySQL and PostgreSQL have server-wide facilities but SQLite can still enforce types, domains, uniqueness, foreign keys, upserts, generated values, triggers, and controlled access within a local database.

## What was good?

The rejected inserts demonstrated four kinds of integrity in a clear way: domain, type, referential, and entity constraints. It was also good to observe replay-safe ingestion, alarms, audit rows, and read-only access in one real SQLite database.

## What was difficult?

The trigger timing and access-control distinctions were difficult at first. The before-trigger timing experiment required checking database visibility, while the read-only exercise showed that SQLite has useful connection and file controls but not server-style per-user authorization.

## Exploration and show stoppers

I tested an alarm trigger as both `BEFORE` and `AFTER`, including whether the inserted reading wa+ already visible. I also tested SQLite read-only modes and a Windows file read-only attribute. There was no implementation blocker, but the POSIX permission commands could not be run directly in this Windows environment.

## Interaction with peers and instructors

I discussed where application validation ends and database enforcement begins. Feedback helped clarify that triggers should be used for consistent derived side effects, but broad business rules are often easier to audit and maintain elsewhere.

## How did you verify AI suggestions?

I tested AI-generated constraint and trigger SQL against `edge.db` with foreign keys enabled. I used rejected inserts to confirm exact constraint behaviour and replayed a reading key to prove that UPSERT updated rather than duplicated it. Trigger timing was verified by querying the reading from inside the probe and checking the stored alarm and audit rows afterward.

## Help and extra work

Teammates and the module evidence helped compare constraint outcomes and trigger semantics. I performed the timing probe and read-only checks, then restored every test change. I also used a safe reporting view so a reader could access useful aggregates without direct access to the operational table.
