"""Benchmark the warehouse dashboard and single-day lookup."""
import sqlite3
import statistics
import time
from pathlib import Path


DB = Path(__file__).with_name("warehouse.db")
RUNS = 3

if not DB.exists():
    raise SystemExit(f"{DB} not found - run Module03/setup.sql first")

DASHBOARD = """
SELECT c.city, COUNT(DISTINCT c.customer_id) AS customers,
       SUM(ol.qty * p.price) AS revenue
FROM customer c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_line ol ON ol.order_id = o.order_id
JOIN product p ON p.product_id = ol.product_id
WHERE o.ordered_on >= '2025-01-01'
  AND o.ordered_on < '2026-01-01'
GROUP BY c.city
ORDER BY revenue DESC
"""

DAY_LOOKUP = """
SELECT o.order_id, o.ordered_on, c.name
FROM orders o
JOIN customer c ON c.customer_id = o.customer_id
WHERE o.ordered_on = '2026-02-14'
"""


def median_ms(conn, sql):
    conn.execute(sql).fetchall()
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        conn.execute(sql).fetchall()
        times.append((time.perf_counter() - start) * 1000)
    median = statistics.median(times)
    spread = f"{min(times):.3f}-{max(times):.3f}"
    return median, spread


def plan(conn, sql):
    return "\n".join(row[3] for row in conn.execute(
        "EXPLAIN QUERY PLAN " + sql
    ))


for name, sql in (
    ("baseline", DASHBOARD),
    ("dashboard", DAY_LOOKUP),
):
    conn = sqlite3.connect(DB)
    if name == "baseline":
        conn.execute("DROP INDEX IF EXISTS ix_orders_ordered_on")
        conn.execute("DROP INDEX IF EXISTS ix_orderline_order")
        conn.execute("DROP INDEX IF EXISTS ix_orderline_product")

        median, spread = median_ms(conn, DASHBOARD)
        print(f"baseline      {median:8.3f} ms [{spread}]")
        print(plan(conn, DASHBOARD))

        conn.execute("CREATE INDEX ix_orders_ordered_on ON orders(ordered_on)")
        median, spread = median_ms(conn, DASHBOARD)
        print(f"date-index    {median:8.3f} ms [{spread}]")
        print(plan(conn, DASHBOARD))

        conn.execute("CREATE INDEX ix_orderline_order ON order_line(order_id)")
        median, spread = median_ms(conn, DASHBOARD)
        print(f"line-index    {median:8.3f} ms [{spread}]")
        print(plan(conn, DASHBOARD))

        conn.execute("CREATE INDEX ix_orderline_product ON order_line(product_id)")
        median, spread = median_ms(conn, DASHBOARD)
        print(f"product-index {median:8.3f} ms [{spread}]")
        print(plan(conn, DASHBOARD))
    else:
        median, spread = median_ms(conn, sql)
        print(f"\n{sql.split()[1].lower():14s} {median:8.3f} ms [{spread}]")
        print(plan(conn, sql))
    conn.close()
