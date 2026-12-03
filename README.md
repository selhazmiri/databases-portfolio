# Databases Portfolio

Portfolio for the HSBI Databases course. This repository records module
learning goals, task solutions, runnable examples, measurements, and
reflections. Generated database files are rebuilt from source scripts rather
than committed.

## Table of Contents

- [Portfolio Overview](#portfolio-overview)
- [Module 1 — Introduction and Local-First Foundations](#module-1--introduction-and-local-first-foundations)
- [Module 2 — Data Contracts and Legacy Schemas](#module-2--data-contracts-and-legacy-schemas)
- [Module 3 — LLM-Assisted SQL and Query Profiling](#module-3--llm-assisted-sql-and-query-profiling)
- [Module 4 — Data Integrity and Triggers](#module-4--data-integrity-and-triggers)
- [Module 5 — Normalization](#module-5--normalization)
- [Module 6a — Analytical Workloads](#module-6a--analytical-workloads)
- [Module 6b — Polyglot Persistence](#module-6b--polyglot-persistence)
- [Reflections](#reflections)
- [Learning Goals](#learning-goals)
- [Reproducing the Environment](#reproducing-the-environment)
- [Team](#team)

## Portfolio Overview

Each module links its learning goals to task solutions and evidence. The
module pages are the source of detailed procedures and results.

## Module 1 — Introduction and Local-First Foundations

[Module 1: all tasks, learning goals, and solutions](Module01/README.md)

Learning goals: understand the course and portfolio workflow; configure Git
and a reproducible `uv` environment; distinguish embedded and client/server
databases; load and query telemetry; and verify generated SQL.

## Module 2 — Data Contracts and Legacy Schemas

[Module 2: ER modeling, integrity checks, and data contracts](Module02/README.md)

Learning goals: reconstruct an ER model, find integrity defects, identify
keys and relationships, and encode data rules in Pydantic and SQLAlchemy.

## Module 3 — LLM-Assisted SQL and Query Profiling

[Module 3: query correctness, plans, indexes, and SQL injection](Module03/README.md)

Learning goals: write reports with joins and aggregates, read SQLite query
plans, measure indexes, verify generated SQL, and use bound parameters.

## Module 4 — Data Integrity and Triggers

[Module 4: constraints, ingestion, triggers, and access control](Module04/README.md)

Learning goals: enforce data domains and relationships, use generated
columns, ingest replayed readings safely, and implement alarm/audit behavior.

## Module 5 — Normalization

[Module 5: normalization notes](Module05/Read.MD)

Learning goals and normalization evidence are documented with the module
materials, including the recommendation and query-plan notes.

## Module 6a — Analytical Workloads

[Module 6a: SQLite, DuckDB, Parquet, and workload boundary](Module06a/README.md)

Learning goals: export report history to Parquet, compare equivalent queries,
read DuckDB plans, measure point operations, and document refresh strategy.

## Module 6b — Polyglot Persistence

[Module 6b: JSON, key-value access, concurrency, and storage decisions](Module06b/README.md)

Learning goals: query indexed JSON, compare key-value stores, explain
concurrency trade-offs, and choose storage per workload based on evidence.

## Reflections

- [Reflection 1](Reflections/ref01.md)
- [Reflection 2](Reflections/ref02.md)
- [Reflection 3](Reflections/ref03.md)
- [Reflection 4](Reflections/ref04.md)
- [Reflection 5](Reflections/ref05.md)
- [Reflection 6a](Reflections/ref06.md)
- [Reflection 6b](Reflections/ref06b.md)

## Learning Goals

Across the portfolio, I practice modeling relational data, enforcing
integrity, writing and verifying SQL, profiling queries, selecting indexes,
comparing embedded and server databases, processing analytical data, and
defending storage choices with measurements.

## Reproducing the Environment

Install `uv`, then run:

```powershell
uv sync
uv run uv-check.py
```

The Python version is pinned in [`.python-version`](.python-version), and
[`uv.lock`](uv.lock) records exact dependencies. Database, virtual
environment, generated CSV, and secret files are excluded by
[`.gitignore`](.gitignore).

## Team

- Sara El Hazmiri — [GitHub](https://github.com/selhazmiri)
- Louay — [GitHub](https://github.com/louayXO)
- Favour Atem — [GitHub](https://github.com/Favouratem)
- John Manu Opoku — [Database Portfolio](https://github.com/natureblackmore-20/Database_Protfolio)

## Summary

This portfolio collects my database course tasks, solutions, measurements, and reflections.
