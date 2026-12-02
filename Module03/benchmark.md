# Module 3 benchmark evidence

Run the benchmark with:

```powershell
uv run python Module03\bench.py
```

## Dashboard plan

Before indexes, a typical SQLite plan includes:

```text
SCAN orders
SEARCH customer USING INTEGER PRIMARY KEY
SEARCH order_line USING AUTOMATIC COVERING INDEX
SEARCH product USING INTEGER PRIMARY KEY
USE TEMP B-TREE FOR GROUP BY
USE TEMP B-TREE FOR ORDER BY
```

The exact plan depends on SQLite version and statistics.

## Index observations

Measured on this workstation:

| Configuration | Dashboard median | Day lookup median |
|---|---:|---:|
| Baseline | 308.251 ms | 0.599 ms |
| `ix_orders_ordered_on` | 286.493 ms | — |
| `ix_orders_ordered_on` + `ix_orderline_order` | 2961.856 ms | — |
| Plus `ix_orderline_product` | 2743.520 ms | — |

The dashboard's plan changed after `ix_orderline_order` was added: SQLite
searched `ix_orders_ordered_on`, then used `ix_orderline_order` for each
order. This drove the median from 286.493 ms to 2961.856 ms, a negative
result that demonstrates why extra indexes are not automatically beneficial.
Adding `ix_orderline_product` did not remove that indexed-join cost.

For the 2025 dashboard:

- `ix_orders_ordered_on` does not guarantee a dashboard plan or timing change
  because the date filter covers most of the generated 540-day range.
- `ix_orderline_order` can introduce an indexed join that is slower than a
  table scan for a 240,000-row fact table.
- `ix_orderline_product` is not used by the dashboard because `product` is
  reached by its primary key.
- A direct filter on `order_line.product_id` can use
  `ix_orderline_product`.

The single-day `ordered_on = ...` lookup is the clear index case: without the
index SQLite scans `orders`; with `ix_orders_ordered_on` it searches the index.

The benchmark itself reports median wall-clock times for at least three runs
and a min-max spread. A plan change is stronger evidence than a small timing
delta.
