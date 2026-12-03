# Module 2 — Data Contracts & Reading Legacy Schemas

[← Back to front page](../README.md) | [Quick module index](./00-index.md) |
[Reflection 2](../Reflections/ref02.md)

This module reconstructs a maintenance database from an undocumented legacy
schema, proves its integrity defects, repairs the model, and expresses the
repaired model as executable code.

## Learning goals

By the end of this module, I can:

1. Reconstruct an ER/EER model from an SQL schema.
2. Prove integrity defects with SQL queries.
3. Distinguish entities, attributes, relationships, natural keys, and
   surrogate keys.
4. Express a repaired schema with Pydantic and SQLAlchemy.
5. State and encode business rules that the legacy database omitted.

## Table of contents

- [Task A — Study and pod notes](#task-a--study-and-pod-notes)
- [Task B — Sketch four relationships](#task-b--sketch-four-relationships)
- [Task 1 — Reconstruct the ER model](#task-1--reconstruct-the-er-model)
- [Task 2 — Prove integrity defects](#task-2--prove-integrity-defects)
- [Task 3 — Write the data contract](#task-3--write-the-data-contract)
- [Stretcher — Machine inheritance](#stretcher--machine-inheritance)
- [Stretcher — Mermaid ER lab](#stretcher--mermaid-er-lab)
- [Portfolio evidence](#portfolio-evidence)

## Dataset setup

The reproducible legacy database is built with:

```powershell
Get-Content -Raw Module02\setup.sql | sqlite3 Module02\legacy.db
```

The setup script creates the exact legacy tables and inserts the supplied
machine, part, and maintenance-job rows. It also enables foreign-key checking
for validation queries where an integrity check is needed.

The database intentionally contains defects. It is evidence of the original
schema, not a repaired schema.

## Task A — Study and pod notes

Study entities, attributes, cardinality, keys, and normalization. Compare
concepts with primary sources and verify LLM claims against `legacy.db`.

Evidence: [study-log.md](./study-log.md)

## Task B — Sketch four relationships

The sketch exercise covers:

1. One-to-one machine and nameplate.
2. One-to-many machine and maintenance readings.
3. Many-to-many maintenance jobs and parts.
4. EER generalization for CNC mills and injection molders.

The Mermaid and inherited-model sketches are recorded in
[mermaid-lab.md](./mermaid-lab.md) and
[inheritance.md](./inheritance.md).

## Task 1 — Reconstruct the ER model

The intended entities are `Machine`, `Part`, `MaintenanceJob`, `Technician`,
and `JobPart`.

The relationships are:

| Relationship | Cardinality | Rule |
|---|---|---|
| Machine — MaintenanceJob | 1:N | Each job belongs to one machine |
| Technician — MaintenanceJob | 1:N | Each job is performed by one technician |
| MaintenanceJob — JobPart | 1:N | A job can have several part rows |
| Part — JobPart | 1:N | One part can occur in several jobs |
| MaintenanceJob — Part | M:N | A job uses many parts; a part is used in many jobs |

The legacy text also hides a many-to-many relationship. `parts_used` is an
ambiguous comma-separated list and cannot serve as a reliable foreign key.

Evidence: [er-audit.md](./er-audit.md)

## Task 2 — Prove integrity defects

Run and save queries for:

1. Orphan maintenance jobs.
2. Duplicate natural keys.
3. Text stored instead of a numeric price.
4. Invalid installed dates.
5. A comma-separated m:n list that cannot join reliably.

Evidence: [er-audit.md](./er-audit.md)

## Task 3 — Write the data contract

Run:

```powershell
uv run python Module02\contract.py
```

The script exports Pydantic application models and SQLAlchemy table
definitions. It also prints the corrected SQLite DDL.

Evidence: [contract.py](./contract.py)

Constraints are divided between layers:

- Pydantic validates serial prefixes and real Python dates before application
  records reach the database.
- SQLAlchemy/SQLite enforce primary keys, foreign keys, uniqueness,
  nullability, and numeric types regardless of the calling application.

## Stretcher — Machine inheritance

The `Machine` supertype can use either a discriminator column or separate
subtype tables.

Evidence: [inheritance.md](./inheritance.md)

## Stretcher — Mermaid ER lab

The Mermaid lab contains three curated diagram types, an explicit round-trip
experiment, cardinality analysis, and inheritance critique.

Evidence: [mermaid-lab.md](./mermaid-lab.md)

## Portfolio evidence

- [ ] [setup.sql](./setup.sql) and [legacy.db](./legacy.db)
- [ ] [study-log.md](./study-log.md)
- [ ] [er-audit.md](./er-audit.md)
- [ ] [contract.py](./contract.py) and [corrected-ddl.sql](./corrected-ddl.sql)
- [ ] [inheritance.md](./inheritance.md)
- [ ] [mermaid-lab.md](./mermaid-lab.md)
- [ ] [Reflection 2](../Reflections/ref02.md)

## Summary

Module 2 reconstructs a legacy database model, identifies integrity defects, and documents a repaired data contract.
