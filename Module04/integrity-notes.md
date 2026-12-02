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
