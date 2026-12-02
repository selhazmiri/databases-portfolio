"""Compare 20,000 key-value sets and gets in shelve and SQLite."""
import shelve
import sqlite3
import time
from pathlib import Path


here = Path(__file__).parent
count = 20_000
shelve_path = str(here / "sessions")

with shelve.open(shelve_path) as store:
    start = time.perf_counter()
    for index in range(count):
        store[f"session-{index}"] = (
            f"user-{index % 100}:filter=city:{index % 4}"
        )
    shelve_set = time.perf_counter() - start

    start = time.perf_counter()
    for index in range(count):
        _ = store[f"session-{index}"]
    shelve_get = time.perf_counter() - start

connection = sqlite3.connect(here / "sessions.db")
connection.execute("""
    CREATE TABLE IF NOT EXISTS session(
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    )
""")
connection.execute("DELETE FROM session")
start = time.perf_counter()
connection.executemany(
    "INSERT OR REPLACE INTO session(key, value) VALUES (?, ?)",
    (
        (
            f"session-{index}",
            f"user-{index % 100}:filter=city:{index % 4}",
        )
        for index in range(count)
    ),
)
connection.commit()
sqlite_set = time.perf_counter() - start

start = time.perf_counter()
for index in range(count):
    connection.execute(
        "SELECT value FROM session WHERE key = ?",
        (f"session-{index}",),
    ).fetchone()
sqlite_get = time.perf_counter() - start

print(f"shelve set={shelve_set:.3f}s get={shelve_get:.3f}s")
print(f"sqlite set={sqlite_set:.3f}s get={sqlite_get:.3f}s")
print("row count:", connection.execute(
    "SELECT COUNT(*) FROM session"
).fetchone()[0])
connection.close()
