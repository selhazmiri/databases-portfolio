"""Reproduce the Module 1 query results and SQLite query plan."""

import sqlite3
import time
from pathlib import Path


database = Path(__file__).with_name("telemetry.db")
if not database.exists():
    raise SystemExit("Run generate_telemetry.py and load_telemetry.py first.")

connection = sqlite3.connect(database)
queries = [
    (
        "rows_per_machine",
        """
        SELECT machine, COUNT(*) AS reading_count
        FROM readings
        GROUP BY machine
        ORDER BY machine
        """,
        (),
    ),
    (
        "peak_vibration",
        """
        SELECT machine, MAX(vib_rms) AS peak_vibration
        FROM readings
        GROUP BY machine
        ORDER BY machine
        """,
        (),
    ),
    (
        "above_alarm",
        "SELECT COUNT(*) FROM readings WHERE vib_rms > ?",
        (2.0,),
    ),
    (
        "overnight_average",
        """
        SELECT machine,
               ROUND(AVG(spindle_load), 3) AS average_load,
               COUNT(*) AS reading_count
        FROM readings
        WHERE time(ts) > ?
        GROUP BY machine
        ORDER BY average_load DESC
        """,
        ("18:00:00",),
    ),
]

for label, sql, parameters in queries:
    started = time.perf_counter()
    rows = connection.execute(sql, parameters).fetchall()
    elapsed_ms = (time.perf_counter() - started) * 1000
    print(f"{label}: {rows}; elapsed_ms={elapsed_ms:.3f}")

overnight_sql = queries[-1][1]
plan = connection.execute(
    f"EXPLAIN QUERY PLAN {overnight_sql}", queries[-1][2]
).fetchall()
print(f"overnight_plan: {plan}")

wrong_rows = connection.execute(
    """
    SELECT machine, COUNT(*)
    FROM readings
    WHERE ts LIKE ?
    GROUP BY machine
    ORDER BY machine
    """,
    ("%18%",),
).fetchall()
print(f"incorrect_like_count: {wrong_rows}")

total_rows = connection.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
print(f"total_rows: {total_rows}")
print(f"database_bytes: {database.stat().st_size}")
print(f"database_mib: {database.stat().st_size / (1024 * 1024):.2f}")
connection.close()
