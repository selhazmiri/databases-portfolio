"""Compare equivalent aggregates using five interleaved runs."""
import sqlite3
import statistics
import time
from pathlib import Path

import duckdb


RUNS = 5
here = Path(__file__).parent
sqlite = sqlite3.connect(here / "history.db")
duck = duckdb.connect()
parquet = (here / "report_history.parquet").as_posix()

DASHBOARD = """SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM {source} WHERE done_on >= '2026-01-01'
GROUP BY machine_id, site, technician"""

MONTHLY = """SELECT strftime(done_on, '%Y-%m') AS month, machine_id,
       COUNT(*) AS jobs, SUM(part_price) AS cost
FROM {source} GROUP BY month, machine_id
ORDER BY month, machine_id"""


def timed_ms(function):
    start = time.perf_counter()
    function()
    return (time.perf_counter() - start) * 1000


def spread(times):
    return f"{min(times):.1f}-{max(times):.1f}"


for name, sql in (("dashboard", DASHBOARD), ("monthly", MONTHLY)):
    sqlite_sql = sql.format(source="report_history")
    duck_sql = sql.format(source=f"read_parquet('{parquet}')")
    run_sqlite = lambda sql=sqlite_sql: sqlite.execute(sql).fetchall()
    run_duckdb = lambda sql=duck_sql: duck.execute(sql).fetchall()

    run_sqlite()
    run_duckdb()

    sqlite_times = []
    duck_times = []
    for _ in range(RUNS):
        sqlite_times.append(timed_ms(run_sqlite))
        duck_times.append(timed_ms(run_duckdb))

    sqlite_median = statistics.median(sqlite_times)
    duck_median = statistics.median(duck_times)
    print(
        f"{name:10s} sqlite {sqlite_median:7.1f} ms "
        f"[{spread(sqlite_times)}] duckdb {duck_median:6.1f} ms "
        f"[{spread(duck_times)}] {sqlite_median / duck_median:6.1f}x"
    )
