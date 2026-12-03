# Integrity study notes

## Unconstrained scratch table

An unconstrained table accepts all of these rows:

```text
1 | temp_c | 9000
1 | temp_c | hot
2 | bogus  | -500
```

The strange values demonstrate missing entity, domain, and type controls.

## Integrity layers

| Test | Rejected layer | SQL mechanism |
|---|---|---|
| Duplicate machine/metric | Entity integrity | `UNIQUE` |
| Missing sensor | Referential integrity | `FOREIGN KEY` |
| Impossible temperature | Domain integrity | `CHECK` |
| Text in `REAL` | Domain/type integrity | `STRICT` |

## NULL behavior

A `CHECK` expression that evaluates to `NULL` passes in SQLite. A row can
therefore evade `CHECK(value >= -273.15)` if `value` is NULL, but `NOT NULL`
separately rejects it.

## Plausible-but-wrong values

The constraints do not verify that a temperature sensor reports the actual
temperature at a named machine. For example, `41.5` is possible but could be
stale or incorrectly attached to sensor 1. Such context needs application,
calibration, and traceability checks beyond SQL constraints.

## Pod discussion preparation

- An unconstrained SQLite table accepted the impossible temperature `9000`,
  the text value `'hot'` in a `REAL` column, and the unknown metric `'bogus'`.
- `CHECK` with `NULL` is a common trap: a check expression that evaluates to
  unknown does not fail. `NOT NULL` must be declared separately.
- `UNIQUE(machine_id, metric)` protects the sensor's natural key; a foreign
  key protects references from readings to sensors.
- `PRAGMA foreign_keys = ON` applies to one connection. It must be set on
  every writer connection, not just during database setup.
- A `CHECK` is for row-local predicates. Cross-row or cross-table effects,
  such as recording an audit row, require a foreign key or trigger as
  appropriate.

These are my prepared answers for Task B; the actual pod read-out and
discussion with a neighboring pod still need to happen in class.
