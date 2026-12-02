# DuckDB benchmark notes

## Dataset and export

| Check | Result |
|---|---:|
| `history.db` rows | 2,000,000 |
| Parquet rows | 2,000,000 |
| SQLite `SUM(part_price)` | 21,000,000.00 |
| Parquet `SUM(part_price)` | 21,000,000.00 |
| Snappy/reference Parquet size | 2.40 MB |
| Zstandard refresh size | 1,439,670 bytes |

The CSV export was rerun after normalizing the Module 5 source schema to the
seven Module 6a report columns. The row count and sum matched, so the benchmark
was comparing the same data.

## Interleaved race

Five interleaved runs were used. Each engine was warmed once before the timed
runs, and the median plus min-max spread was recorded.

| Query | SQLite median | SQLite spread | DuckDB median | DuckDB spread | Ratio |
|---|---:|---|---:|---|---:|
| Dashboard | 4033.0 ms | 3688.0-4497.1 ms | 27.6 ms | 25.1-29.4 ms | 146.0x |
| Monthly | 3189.1 ms | 3095.0-3368.6 ms | 84.8 ms | 78.4-93.9 ms | 37.6x |

## Physical plan

The DuckDB table scan read only `machine_id`, `site`, `technician`, and
`part_price`, processed 2,000,000 rows, and passed those rows to a projection.
`HASH_GROUP_BY` emitted 350 groups. SQLite's plan scanned `report_history`
sequentially and used a temporary B-tree for grouping.

The full plan is saved in
[`plan-output.txt`](./plan-output.txt).

## Engine boundary

| Operation | SQLite | DuckDB |
|---|---:|---:|
| 1,000 individual inserts | 1.9 ms | 1582.7 ms |
| 1,000 primary-key lookups | 2.5 ms | 996.6 ms |
| Batched inserts | 0.9 ms | 788.5 ms |

The point workload is strongly better on SQLite. Batched writes improve both
engines but do not change the engine boundary.

## Refresh verification

Two runs completed successfully:

```text
rows=2000000 checksum=21000000.00 size=1439670 elapsed_ms=2826.9
rows=2000000 checksum=21000000.00 size=1439670 elapsed_ms=3095.1
```

The refresh verifies row count and aggregate total. It does not independently
verify every field, every row's key, or the freshness of the source snapshot.
