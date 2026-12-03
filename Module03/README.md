# Module 3 — LLM-Assisted SQL & Query Profiling

[← Back to front page](../README.md) | [Reflection 3](../Reflections/ref03.md)

This module uses a generated warehouse database to verify SQL produced by an
LLM. Every query is checked for correctness, profiled with
`EXPLAIN QUERY PLAN`, benchmarked, and tested for SQL-injection safety.

## Learning goals

1. Build joins, aggregation, subqueries, and window reports.
2. Read SQLite access plans and distinguish `SCAN`, `SEARCH`, and covering
   indexes.
3. Benchmark indexes and explain negative and positive results.
4. Verify LLM SQL through algebra, plans, data checks, and edge cases.
5. Prevent SQL injection using bound parameters.

## Table of contents

- [Setup](#setup)
- [Task 1 — Ask an LLM and verify](#task-1--ask-an-llm-and-verify)
- [Task 2 — Index benchmark](#task-2--index-benchmark)
- [Task 3 — Injection drill](#task-3--injection-drill)
- [Task 4 — Relational algebra](#task-4--relational-algebra)
- [Task 5 — Window and subquery stretcher](#task-5--window-and-subquery-stretcher)
- [Portfolio evidence](#portfolio-evidence)

## Setup

Rebuild the warehouse from the repository root:

```powershell
sqlite3 Module03\warehouse.db ".read Module03\setup.sql"
sqlite3 Module03\warehouse.db "SELECT 'orders',COUNT(*) FROM orders UNION ALL SELECT 'lines',COUNT(*) FROM order_line;"
```

Expected counts are 60,000 orders and 240,000 order lines.

## Task 1 — Ask an LLM and verify

The prompt, generated SQL, prediction, plan, and correctness analysis are in
[sql-notes.md](./sql-notes.md).

The reference SQL joins customer, orders, order lines, and products. It counts
distinct customers and sums 2025 revenue by city.

## Task 2 — Index benchmark

Run:

```powershell
uv run python Module03\bench.py
```

The benchmark requires at least three runs per configuration and reports
median timing, min/max spread, and `EXPLAIN QUERY PLAN`.

Index configurations are tested independently:

1. Baseline.
2. `ix_orders_ordered_on`.
3. Plus `ix_orderline_order`.
4. Plus `ix_orderline_product`.

The one-day lookup is also compared before and after the date index.

Evidence: [bench.py](./bench.py) and [benchmark.md](./benchmark.md).

## Task 3 — Injection drill

Run:

```powershell
uv run python Module03\injection_demo.py
```

The script demonstrates a vulnerable string-built query, an injection
payload, and the bound-parameter equivalent.

Evidence: [injection_demo.py](./injection_demo.py) and
[sql-notes.md](./sql-notes.md).

## Task 4 — Relational algebra

The dashboard query is represented in [sql-notes.md](./sql-notes.md) as
selection, projection, joins, grouping, and the SQL equivalent.

## Task 5 — Window and subquery stretcher

[window-subquery.sql](./window-subquery.sql) contains correlated-subquery and
window-function rewrites for late orders, including plans to compare.

## Portfolio evidence

- [ ] [setup.sql](./setup.sql) and [warehouse.db](./warehouse.db)
- [ ] [sql-notes.md](./sql-notes.md)
- [ ] [bench.py](./bench.py) and [benchmark.md](./benchmark.md)
- [ ] [injection_demo.py](./injection_demo.py)
- [ ] [window-subquery.sql](./window-subquery.sql)
- [ ] [Reflection 3](../Reflections/ref03.md)

## Summary

Module 3 practises writing and verifying SQL, reading query plans, benchmarking indexes, and preventing SQL injection.
