"""Capture DuckDB's executed physical plan."""
import sqlite3
from pathlib import Path

import duckdb


here = Path(__file__).parent
parquet = (here / "report_history.parquet").as_posix()

con = duckdb.connect()
plan = con.execute(f"""
    EXPLAIN ANALYZE
    SELECT machine_id, site, technician, SUM(part_price) AS cost
    FROM read_parquet('{parquet}')
    GROUP BY machine_id, site, technician
""").fetchall()[0][1]
print(plan)

sqlite = sqlite3.connect(here / "history.db")
print("\nSQLite EXPLAIN QUERY PLAN:")
for row in sqlite.execute("""
    EXPLAIN QUERY PLAN
    SELECT machine_id, site, technician, SUM(part_price) AS cost
    FROM report_history
    WHERE done_on >= '2026-01-01'
    GROUP BY machine_id, site, technician
"""):
    print(row)
