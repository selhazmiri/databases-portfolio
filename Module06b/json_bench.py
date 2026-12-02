"""Explore JSON metadata queries and expression-index plans in SQLite."""
import json
import sqlite3
from pathlib import Path


here = Path(__file__).parent
database = here / "polyglot.db"
database.unlink(missing_ok=True)
connection = sqlite3.connect(database)

connection.executescript("""
CREATE TABLE device(
    device_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    meta TEXT NOT NULL CHECK(json_valid(meta))
) STRICT;
""")

rows = [
    ("cnc-01", {
        "vendor": "Siemens",
        "firmware": "4.2",
        "calibrated": "2026-01-10",
    }),
    ("cnc-02", {"vendor": "Fanuc", "firmware": "3.9"}),
    ("molder-07", {
        "vendor": "Arburg",
        "firmware": "8.1",
        "calibrated": "2025-11-02",
        "nozzle_mm": 2.5,
    }),
]
for index in range(4, 1001):
    rows.append((
        f"device-{index:04d}",
        {
            "vendor": ("Siemens", "Fanuc", "Arburg")[index % 3],
            "firmware": f"{index % 5}.{index % 10}",
        },
    ))

connection.executemany(
    "INSERT INTO device(name, meta) VALUES (?, ?)",
    ((name, json.dumps(metadata)) for name, metadata in rows),
)

print("devices:", connection.execute(
    "SELECT COUNT(*) FROM device"
).fetchone()[0])
print("scalar path:", connection.execute("""
    SELECT name, json_extract(meta, '$.vendor')
    FROM device
    WHERE name IN ('cnc-01', 'cnc-02')
    ORDER BY name
""").fetchall())
print("json_each:", connection.execute("""
    SELECT j.key, j.value
    FROM device AS d, json_each(d.meta) AS j
    WHERE d.name = 'cnc-01'
    ORDER BY j.key
""").fetchall())

connection.executescript("""
CREATE INDEX ix_device_vendor
ON device(json_extract(meta, '$.vendor'));
""")

extract_plan = connection.execute("""
    EXPLAIN QUERY PLAN
    SELECT name FROM device
    WHERE json_extract(meta, '$.vendor') = 'Fanuc'
""").fetchall()
arrow_plan = connection.execute("""
    EXPLAIN QUERY PLAN
    SELECT name FROM device
    WHERE meta ->> '$.vendor' = 'Fanuc'
""").fetchall()

extract_rows = connection.execute("""
    SELECT COUNT(*) FROM device
    WHERE json_extract(meta, '$.vendor') = 'Fanuc'
""").fetchone()[0]
arrow_rows = connection.execute("""
    SELECT COUNT(*) FROM device
    WHERE meta ->> '$.vendor' = 'Fanuc'
""").fetchone()[0]

print("json_extract plan:", extract_plan)
print("arrow plan       :", arrow_plan)
print("matching counts  :", extract_rows, arrow_rows)

try:
    connection.execute(
        "INSERT INTO device(name, meta) VALUES (?, ?)",
        ("bad-json", "{not-json"),
    )
except sqlite3.IntegrityError as error:
    print("invalid JSON rejected:", error)
else:
    raise SystemExit("Expected json_valid constraint to reject malformed JSON")

connection.close()
