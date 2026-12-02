"""Demonstrate SQL injection and the bound-parameter fix."""
import sqlite3
from pathlib import Path


DB = Path(__file__).with_name("warehouse.db")
if not DB.exists():
    raise SystemExit(f"{DB} not found - run Module03/setup.sql first")

conn = sqlite3.connect(DB)


def vulnerable(name: str):
    sql = f"SELECT customer_id, name FROM customer WHERE name = '{name}'"
    return conn.execute(sql).fetchall()


def safe(name: str):
    sql = "SELECT customer_id, name FROM customer WHERE name = ?"
    return conn.execute(sql, (name,)).fetchall()


if __name__ == "__main__":
    print("normal   :", vulnerable("Customer 1"))
    payload = "' OR '1'='1"
    print("injected :", vulnerable(payload)[:3], "...") 
    print("safe     :", safe(payload))
