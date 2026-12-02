"""Measure 10,000 inserts with and without the vibration alarm trigger."""
import sqlite3
import statistics
import time


def run(with_trigger):
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("""
        CREATE TABLE sensor(
            sensor_id INTEGER PRIMARY KEY,
            metric TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE reading(
            reading_id INTEGER PRIMARY KEY,
            sensor_id INTEGER NOT NULL,
            ts TEXT NOT NULL,
            value REAL NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE alarm(
            alarm_id INTEGER PRIMARY KEY,
            sensor_id INTEGER NOT NULL,
            ts TEXT NOT NULL,
            value REAL NOT NULL
        )
    """)
    conn.execute("INSERT INTO sensor VALUES(1,'vib_rms')")
    if with_trigger:
        conn.execute("""
            CREATE TRIGGER trg_benchmark_alarm
            AFTER INSERT ON reading
            FOR EACH ROW
            BEGIN
                INSERT INTO alarm(sensor_id, ts, value)
                VALUES(NEW.sensor_id, NEW.ts, NEW.value);
            END
        """)

    times = []
    for _ in range(3):
        conn.execute("DELETE FROM reading")
        conn.execute("DELETE FROM alarm")
        start = time.perf_counter()
        conn.executemany(
            "INSERT INTO reading(sensor_id, ts, value) VALUES(1,?,?)",
            ((f"2026-03-01 12:{i//60:02d}:{i%60:02d}", 2.1) for i in range(10000)),
        )
        conn.commit()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times), min(times), max(times)


without = run(False)
with_alarm = run(True)
print(
    f"without trigger: median {without[0]:.1f} ms "
    f"[{without[1]:.1f}-{without[2]:.1f}]"
)
print(
    f"with alarm:      median {with_alarm[0]:.1f} ms "
    f"[{with_alarm[1]:.1f}-{with_alarm[2]:.1f}]"
)
