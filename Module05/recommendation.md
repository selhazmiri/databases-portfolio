# Operations recommendation: dashboard and transactional data

## Benchmark table

Warm-cache dashboard timings after dropping `ix_report_machine`; both queries
returned 3,500 groups totaling 722,610.0.

| Design | Dashboard query | Rows changed by one site update | Storage (`dbstat`) | Redundancy |
|---|---:|---:|---:|---|
| Normalized (3NF) | 237.755 ms | 1 | 3,976 KiB | None across normalized facts |
| Denormalized (`report_jobpart`) | 179.528 ms | 4,000 | 14,536 KiB | Site, technician, and part price repeated |

With the report index present, its earlier warm-cache query took 365.867 ms;
after dropping the index, it took 179.528 ms.

## Recommendation memo

Operations should serve the dashboard from the denormalized `report_jobpart` table: in the final warm-cache benchmark it returned the same 3,500 groups and 722,610.0 total in 179.528 ms, versus 237.755 ms for the normalized join. Keep the transactional source tables in Third Normal Form (3NF) so each fact is stored once and updates remain consistent. The trade-off is material: one site change updated 1 normalized row but 4,000 report rows, and the report table used 14,536 KiB versus 3,976 KiB for the normalized tables. Keep the report table fresh with a scheduled, transactional rebuild from the normalized source tables at a cadence agreed with operations; publish the refreshed table only after the rebuild succeeds. This avoids fragile row-by-row synchronization triggers for a large derived table while ensuring a failed refresh does not replace the last good dashboard data. The benchmark also showed that dropping `ix_report_machine` improved the report query from 365.867 ms to 179.528 ms, so retain the index-free scan unless later workload measurements justify adding an index.
