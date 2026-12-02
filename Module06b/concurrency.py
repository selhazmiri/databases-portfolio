"""Demonstrate two SQLite connections contending for a write lock."""
import sqlite3
from pathlib import Path


database = Path(__file__).with_name("concurrency.db")
database.unlink(missing_ok=True)

setup = sqlite3.connect(database, timeout=0)
setup.execute("""
    CREATE TABLE machine(
        machine_id INTEGER PRIMARY KEY,
        parts_produced INTEGER NOT NULL
    )
""")
setup.execute("INSERT INTO machine VALUES (1, 0)")
setup.commit()
setup.close()

writer_a = sqlite3.connect(database, timeout=0)
writer_b = sqlite3.connect(database, timeout=0)
writer_a.execute("BEGIN IMMEDIATE")
writer_a.execute("""
    UPDATE machine
    SET parts_produced = parts_produced + 1
    WHERE machine_id = 1
""")

try:
    writer_b.execute("""
        UPDATE machine
        SET parts_produced = parts_produced + 1
        WHERE machine_id = 1
    """)
except sqlite3.OperationalError as error:
    if "locked" not in str(error).lower():
        raise
    print("writer B:", error)
else:
    raise SystemExit("Expected competing writer to receive a lock error")

writer_a.commit()
writer_b.execute("""
    UPDATE machine
    SET parts_produced = parts_produced + 1
    WHERE machine_id = 1
""")
writer_b.commit()

print("parts_produced:", writer_b.execute(
    "SELECT parts_produced FROM machine WHERE machine_id = 1"
).fetchone()[0])
writer_a.close()
writer_b.close()
