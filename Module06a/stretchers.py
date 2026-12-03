"""Run the optional JSON-enrichment and Parquet row-group exercises."""
import json
import re
import statistics
import time
from pathlib import Path

import duckdb


here = Path(__file__).parent
source = here / "report_history.parquet"
devices_path = here / "devices.json"
sorted_path = here / "report_history_by_date.parquet"
month_start = "2026-03-01"
month_end = "2026-04-01"

con = duckdb.connect()
machine_ids = [
    row[0]
    for row in con.execute(
        "SELECT DISTINCT machine_id "
        f"FROM read_parquet('{source.as_posix()}') ORDER BY machine_id"
    ).fetchall()
]

with devices_path.open("w", encoding="utf-8") as output:
    json.dump(
        [
            {
                "machine_id": machine_id,
                "device_type": "CNC",
                "service_tier": "standard",
            }
            for machine_id in machine_ids
        ],
        output,
    )

device_count = con.execute(f"""
    SELECT COUNT(DISTINCT h.machine_id)
    FROM read_parquet('{source.as_posix()}') h
    JOIN read_json_auto('{devices_path.as_posix()}') d USING (machine_id)
""").fetchone()[0]
print(f"JSON devices: {len(machine_ids)}; joined machines: {device_count}")

con.execute(f"""
    COPY (
        SELECT * FROM read_parquet('{source.as_posix()}')
        ORDER BY done_on
    ) TO '{sorted_path.as_posix()}'
    (FORMAT parquet, COMPRESSION zstd)
""")


def row_group_stats(path):
    return con.execute("""
        SELECT row_group_id, stats_min, stats_max
        FROM parquet_metadata(?)
        WHERE path_in_schema = 'done_on'
        ORDER BY row_group_id
    """, [path.as_posix()]).fetchall()


def overlapping_groups(stats):
    return sum(
        start < month_end and end >= month_start
        for _, start, end in stats
    )


def measure(path):
    query = f"""
        SELECT COUNT(*), ROUND(SUM(part_price), 2)
        FROM read_parquet('{path.as_posix()}')
        WHERE done_on >= '{month_start}'
          AND done_on < '{month_end}'
    """
    con.execute(query).fetchone()
    timings = []
    for _ in range(5):
        started = time.perf_counter()
        result = con.execute(query).fetchone()
        timings.append((time.perf_counter() - started) * 1000)
    plan = con.execute(f"EXPLAIN ANALYZE {query}").fetchone()[1]
    scanned = re.search(r"Row Groups Scanned:\s*(\d+)\s*/\s*(\d+)", plan)
    if scanned is None:
        raise SystemExit(f"Could not read row-group scan count for {path.name}")
    return result, statistics.median(timings), scanned.groups()


original_stats = row_group_stats(source)
sorted_stats = row_group_stats(sorted_path)
original_result, original_ms, original_scanned = measure(source)
sorted_result, sorted_ms, sorted_scanned = measure(sorted_path)

print(
    f"date row groups: original={len(original_stats)}, "
    f"sorted={len(sorted_stats)}"
)
print(
    f"groups overlapping {month_start} to {month_end}: "
    f"original={overlapping_groups(original_stats)}, "
    f"sorted={overlapping_groups(sorted_stats)}"
)
print(
    f"groups scanned by EXPLAIN ANALYZE: "
    f"original={original_scanned[0]}/{original_scanned[1]}, "
    f"sorted={sorted_scanned[0]}/{sorted_scanned[1]}"
)
print(
    f"month result: original={original_result}, sorted={sorted_result}"
)
print(
    f"five-run median: original={original_ms:.2f} ms, "
    f"sorted={sorted_ms:.2f} ms"
)
print(
    f"sorted Parquet size: {sorted_path.stat().st_size} bytes"
)

if original_result != sorted_result:
    raise SystemExit("Date-sorted Parquet returned a different monthly result.")
