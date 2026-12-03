# Key-value benchmark results

Workload: 20,000 sets and 20,000 gets using the same session key/value
pattern. Latest run was on Windows with Python's local `shelve` backend;
timings can vary across platforms and backend implementations.

| Store | Set time | Get time |
|---|---:|---:|
| `shelve` | 15.995 s | 0.203 s |
| SQLite (`executemany` insert, individual key lookup) | 0.055 s | 1.303 s |

In this run SQLite's batched write was roughly two orders of magnitude
faster than `shelve`; `shelve`'s direct get loop was several times faster
than SQLite's per-query Python loop. This is not a universal engine ranking:
Python call overhead, batching, cache state, and the platform-dependent
`shelve` backend all affect the result. Compare orders of magnitude rather
than relying on decimal-level precision.

For disposable per-process session data with direct lookups, `shelve` is a
reasonable simple cache. Choose SQLite when state needs transactions,
durability, SQL queries across sessions, constraints, or a more portable
single database file. SQLite can answer a question such as “how many users
filtered by each city last week?”; `shelve` does not provide that relational
query interface.

Reproduce with `uv run python Module06b\kv_compare.py` on the target machine.
