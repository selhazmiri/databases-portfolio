"""Measure 1,000 individual writes and primary-key lookups."""
import sqlite3
import time

import duckdb


N = 1_000


def run_sqlite():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v REAL)")
    rows = [(i, f"k{i}", i * 1.5) for i in range(N)]

    start = time.perf_counter()
    for row in rows:
        con.execute("INSERT INTO s VALUES (?, ?, ?)", row)
    con.commit()
    insert = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    for i in range(N):
        con.execute("SELECT v FROM s WHERE id = ?", (i,)).fetchone()
    lookup = (time.perf_counter() - start) * 1000

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v REAL)")
    start = time.perf_counter()
    con.executemany("INSERT INTO s VALUES (?, ?, ?)", rows)
    con.commit()
    batched = (time.perf_counter() - start) * 1000
    return insert, lookup, batched


def run_duckdb():
    con = duckdb.connect()
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")

    start = time.perf_counter()
    for i in range(N):
        con.execute("INSERT INTO s VALUES (?, ?, ?)", (i, f"k{i}", i * 1.5))
    insert = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    for i in range(N):
        con.execute("SELECT v FROM s WHERE id = ?", (i,)).fetchone()
    lookup = (time.perf_counter() - start) * 1000

    con = duckdb.connect()
    con.execute("CREATE TABLE s(id INTEGER PRIMARY KEY, k TEXT, v DOUBLE)")
    rows = [(i, f"k{i}", i * 1.5) for i in range(N)]
    start = time.perf_counter()
    con.executemany("INSERT INTO s VALUES (?, ?, ?)", rows)
    batched = (time.perf_counter() - start) * 1000
    return insert, lookup, batched


sqlite_insert, sqlite_lookup, sqlite_batch = run_sqlite()
duck_insert, duck_lookup, duck_batch = run_duckdb()

print(
    f"inserts sqlite {sqlite_insert:8.1f} ms | duckdb {duck_insert:8.1f} ms"
)
print(
    f"lookups sqlite {sqlite_lookup:8.1f} ms | duckdb {duck_lookup:8.1f} ms"
)
print(
    f"batched sqlite {sqlite_batch:8.1f} ms | duckdb {duck_batch:8.1f} ms"
)
