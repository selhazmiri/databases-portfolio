# Key-value benchmark results

Workload: 20,000 sets and 20,000 gets using the same session key/value pattern.
The benchmark ran on Windows with Python's local `shelve` backend; results can
vary substantially across platforms and backend implementations.

| Store | Set time | Get time |
|---|---:|---:|
| `shelve` | 18.506 s | 0.482 s |
| SQLite (`executemany` insert, indexed key lookup) | 0.079 s | 4.115 s |

SQLite's batched write was much faster on this machine, while the
Python-per-query SQLite lookup loop was slower than `shelve` reads. This is
not a universal engine ranking: Python call overhead, batching, cache state,
and the `shelve` backend all affect the result.

For disposable per-process session data with direct lookups, `shelve` is a
reasonable simple cache. Choose SQLite when the state needs transactions,
durability, SQL queries across sessions, constraints, or a single portable
file. SQLite can answer a query such as “how many sessions used each city
filter?”; `shelve` does not provide that relational query interface.

Re-run with `uv run python Module06b\kv_compare.py` before final submission
if using a different computer.
