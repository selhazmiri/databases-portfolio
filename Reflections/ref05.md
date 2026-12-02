# Reflection 5

## Take-away

I should preserve facts in a normalised design unless repeated measurements show that a denormalized representation is worth the added storage and staleness risk. A 3NF schema is easier to update and avoids anomalies, while a report table can improve read-heavy dashboards.

## What was good?

It was good to move beyond diagrams and prove normalisation through a 200,000-row dataset. The update, insert, and delete anomaly examples made the cost of repeated facts concrete, and the measured report-table comparison gave a useful basis for a recommendation.

## What was difficult?

The most difficult part was separating logical correctness from performance assumptions. A denormalized table or an added index can reduce work in some plans but add maintenance cost and stale-data risk in others. The domain assumptions in the functional dependencies also had to be stated explicitly.

## Exploration and show stoppers

I explored update anomalies, split the flat dataset into 3NF tables, measured joined and report-table dashboards, and compared SQLite with DuckDB. Dropping the report index was useful because it showed how plan shape and engine capabilities change the result. There was no major blocker.

## Interaction with peers and instructors

I discussed the benchmark and staleness policy with classmates. Their questions helped make the recommendation conditional on measured workload rather than presenting denormalisation as universally fast.

## How did you verify AI suggestions?

I verified SQL and recommendations by running the setup, integrity checks, joins, `EXPLAIN QUERY PLAN`, and repeated timings. I compared 3NF output with the flat source, checked foreign-key violations, and used the measured report-table rebuild and index costs. I did not accept a faster-looking query as better unless it preserved results and was part of a valid plan.

## Help and extra work

Classmates gave feedback on the benchmark interpretation and refresh strategy. I produced the 3NF checks and the recorded evidence for the final operations recommendation. The valuable extra work was defining a transactional rebuild and refresh policy so the dashboard would not silently become stale.
