# Reflection 1

## Take-away

I want to remember that database choices should follow the actual workload. For a small local engineering application, SQLite and a reproducible local toolchain are often simpler and more appropriate than introducing a server. I would start with the data needs, the expected users, and the deployment environment before choosing a database.

## What was good?

Setting up uv, Python, SQLite, DuckDB, and Datasette gave me one repeatable workflow across the tools in this module. Loading the telemetry CSV and querying real rows helped me see the difference between a database concept and a working engineering data pipeline.

## What was difficult?

The embedded and client/server database comparison initially felt abstract. It became difficult to choose between them until I considered memory use, deployment, security, and the expected number of users. I sometimes had to separate a technical limitation from a mistaken assumption that one approach was always better.

## Exploration and show stoppers

I enjoyed testing both embedded and client/server models because the discussion connected directly to machine telemetry and prototype systems. No major issue stopped the work. The overnight timestamp example was useful exploration because it showed that a visually plausible SQL filter could exclude the intended morning data.

## Interaction with peers and instructors

I discussed local-first trade-offs with classmates and compared where SQLite would be enough for a prototype or lab system. The discussion helped me judge whether local simplicity was an advantage or whether future multi-user access would require a server database.

## How did you verify AI suggestions?

I checked the reference SQL for average spindle load against the `readings`
schema and the stated “after 18:00” condition. The bound
`time(ts) > ?` query returned 14,398 evening readings per machine, and
`EXPLAIN QUERY PLAN` showed a table scan. I also compared it with
`ts LIKE '%18%'`, which returned only 6,034 rows per machine because it
matches text fragments in the timestamp rather than a time boundary. This
confirmed that a plausible-looking SQL filter still needs result and plan
checks.

## Help and extra work

Classmates helped confirm the practical examples and clarify the deployment trade-offs. I contributed by loading and querying the generated telemetry data and documenting issues in SQL assumptions. The most valuable extra work was testing generated SQL with known boundary rows instead of trusting the output by appearance.
