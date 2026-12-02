"""Replay-safe CSV ingestion using executemany and UPSERT."""
import csv
import sqlite3
import sys
from pathlib import Path


here = Path(__file__).parent
database = here / "edge.db"
csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "readings.csv"

if not database.exists():
    raise SystemExit(f"{database} not found - run Module04/setup.sql first")
if not csv_path.exists():
    raise SystemExit(f"{csv_path} not found")

with csv_path.open("r", encoding="utf-8", newline="") as source:
    rows = [
        (int(row["sensor_id"]),
         row["ts"],
         float(row["value"]),
         int(row["interval_s"]))
        for row in csv.DictReader(source)
    ]

conn = sqlite3.connect(database)
conn.execute("PRAGMA foreign_keys = ON")
conn.executemany(
    """
    INSERT INTO reading(sensor_id, ts, value, interval_s)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(sensor_id, ts) DO UPDATE SET
        value = excluded.value,
        interval_s = excluded.interval_s
    """,
    rows,
)
conn.commit()

print("input rows:", len(rows))
print("stored key rows:", conn.execute(
    """
    SELECT COUNT(*)
    FROM (
        SELECT sensor_id, ts
        FROM reading
        GROUP BY sensor_id, ts
    )
    """
).fetchone()[0])
print("reading rows:", conn.execute(
    "SELECT COUNT(*) FROM reading"
).fetchone()[0])
