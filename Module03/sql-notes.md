# SQL study and verification notes

## Prompt

```text
SQLite schema:
customer(customer_id, name, city)
product(product_id, sku, price)
orders(order_id, customer_id, ordered_on, status)
order_line(order_id, product_id, qty)

Write a query that returns, for each city, the number of distinct customers
and total 2025 revenue, ordered by revenue descending.
```

## Relational algebra

```text
γ[city](π[city, customer_id](
  σ[ordered_on >= 2025-01-01 AND ordered_on < 2026-01-01]
  (customer ⋈ orders ⋈ order_line ⋈ product)
))
```

The SQL equivalent groups by city, counts distinct customer IDs, sums
`qty * price`, and bounds the date with a half-open interval.

## Predicted plan

Before execution, the main prediction was:

```text
SCAN orders
SEARCH customer USING INTEGER PRIMARY KEY
SCAN order_line
SEARCH product USING INTEGER PRIMARY KEY
USE TEMP B-TREE FOR GROUP BY
USE TEMP B-TREE FOR ORDER BY
```

The actual plan should be captured by running:

```powershell
sqlite3 Module03\warehouse.db ".read Module03\plan.sql"
```

Measured plan: SQLite scanned `order_line`, searched `orders`,
`customer`, and `product` by primary or implicit keys, and used temporary
B-trees for grouping, distinct customer counting, and output sorting.

## SQL injection

String building lets a quote change query syntax or logic. The payload
`' OR '1'='1` is a complete expression in the vulnerable query but remains
ordinary data in a bound parameter.

Escaping quote characters manually is not a real fix because SQL has
different contexts and encodings, numeric values are not the same as text,
and every developer-maintained escape rule is easy to miss. Bound parameters
separate SQL structure from values and make the database responsible for
type-safe data binding.
