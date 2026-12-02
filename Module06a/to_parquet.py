"""Convert the CSV expansion to Parquet and verify it against SQLite."""
import sqlite3
from pathlib import Path

import duckdb


here = Path(__file__).parent
csv_path = here / "report_jobpart.csv"
sqlite_db = here / "history.db"
parquet = here / "report_history.parquet"

con = duckdb.connect()
con.execute(f"""
    COPY (
      SELECT r.job_id + k * 1000000 AS job_id,
             r.machine_id, r.site, r.technician, r.part_no, r.part_price,
             CAST(r.done_on AS DATE) + CAST(k * 91 AS INTEGER) AS done_on
      FROM read_csv_auto('{csv_path.as_posix()}', header=true, encoding='utf-8') r,
           range(0, 10) t(k)
    ) TO '{parquet.as_posix()}' (FORMAT parquet)
""")

parquet_rows = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{parquet.as_posix()}')"
).fetchone()[0]
parquet_sum = con.execute(
    f"SELECT ROUND(SUM(part_price), 2) "
    f"FROM read_parquet('{parquet.as_posix()}')"
).fetchone()[0]

sqlite = sqlite3.connect(sqlite_db)
sqlite_rows = sqlite.execute(
    "SELECT COUNT(*) FROM report_history"
).fetchone()[0]
sqlite_sum = sqlite.execute(
    "SELECT ROUND(SUM(part_price), 2) FROM report_history"
).fetchone()[0]

print(f"parquet rows: {parquet_rows}")
print(f"parquet MB  : {round(parquet.stat().st_size / 1e6, 2)}")
print(f"SQLite sum  : {sqlite_sum}")
print(f"Parquet sum : {parquet_sum}")

if parquet_rows != sqlite_rows or parquet_sum != sqlite_sum:
    raise SystemExit(
        f"Mismatch: SQLite {sqlite_rows}/{sqlite_sum}, "
        f"Parquet {parquet_rows}/{parquet_sum}"
    )
