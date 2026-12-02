"""Refresh and optionally verify the Parquet analytical copy."""
import argparse
import sqlite3
import time
from pathlib import Path

import duckdb


here = Path(__file__).parent
sqlite_db = here / "history.db"
parquet = here / "report_history.parquet"

parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()

start = time.perf_counter()
con = duckdb.connect()
con.execute(f"""
    COPY (
        SELECT * FROM sqlite_scan('{sqlite_db.as_posix()}',
                                  'report_history')
    ) TO '{parquet.as_posix()}'
    (FORMAT parquet, COMPRESSION zstd)
""")
elapsed = (time.perf_counter() - start) * 1000

sqlite = sqlite3.connect(sqlite_db)
sqlite_rows = sqlite.execute(
    "SELECT COUNT(*) FROM report_history"
).fetchone()[0]
sqlite_sum = sqlite.execute(
    "SELECT ROUND(SUM(part_price), 2) FROM report_history"
).fetchone()[0]

parquet_rows = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{parquet.as_posix()}')"
).fetchone()[0]
parquet_sum = con.execute(
    f"SELECT ROUND(SUM(part_price), 2) "
    f"FROM read_parquet('{parquet.as_posix()}')"
).fetchone()[0]

print(
    f"rows={parquet_rows} checksum={parquet_sum:.2f} "
    f"size={parquet.stat().st_size} elapsed_ms={elapsed:.1f}"
)

if args.check:
    print(
        f"check: sqlite rows={sqlite_rows} sum={sqlite_sum:.2f}; "
        f"parquet rows={parquet_rows} sum={parquet_sum:.2f}"
    )
    if sqlite_rows != parquet_rows or sqlite_sum != parquet_sum:
        raise SystemExit("Mismatch detected")
