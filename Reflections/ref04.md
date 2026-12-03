# Reflection 4

## Take-away

My main takeaway is that data integrity is not just a list of rules in an
application. The database can enforce important rules at the point where data
is stored, even when a write comes from a script or is replayed after a
connection problem. Constraints, transactions, and triggers each protect a
different part of that boundary.

## What was useful?

Testing the rules against SQLite made their purpose concrete. The unconstrained
table accepted an impossible temperature, text in a numeric column, and an
unknown metric. The `STRICT` table, `CHECK` constraints, and key constraints
then rejected those cases. The generated `energy_j` column was useful too: it
showed how the database can calculate a value consistently instead of relying
on each writer to calculate it correctly.

## What challenged me?

The replay test helped me notice an edge case in the audit design. An UPSERT
can take its update path even when a replay contains the same value. Without
checking whether the value actually changed, the audit trigger would log a
change that never happened. Adding a `WHEN NEW.value IS NOT OLD.value`
condition made the audit trail more meaningful.

I also had to distinguish a `CHECK` constraint from `NOT NULL`. A check can
pass when its expression evaluates to `NULL`, so required fields need their
own `NOT NULL` rule.

## What did I find?

The two ingestion runs both stored three rows, and neither created audit
events for unchanged values. A later update from `2.7` to `1.4` created one
audit record, while vibration readings above `2.0` created alarms. In the
10,000-row benchmark, the alarm-trigger run took a median of 68.9 ms compared
with 25.3 ms without it. That is a noticeable cost in this test, so triggers
should be used deliberately and measured on the workload they affect.

The trigger-timing exercise showed that the new reading was not visible to a
query inside the `BEFORE INSERT` probe, but was visible inside the
`AFTER INSERT` probe. For this alarm, `AFTER` fits because the alarm records a
side effect of a reading that has been inserted.

## Access control and limitations

SQLite's read-only URI rejected a delete, and the Windows read-only file
attribute rejected a write. The `machine_health` view provides a useful
reporting shape, but it does not create per-user permissions by itself.
Unlike PostgreSQL roles, file-level access cannot separate tenants that all
connect through one application identity. A shared multi-tenant service needs
authorization at the application and server/database layers.

## How I verified the work

I ran the schema and constraint cases against SQLite with foreign keys
enabled, replayed the CSV twice, inspected the alarm and audit rows, and
queried the database from a read-only connection. I also ran the trigger
timing script and benchmark. Those checks helped me distinguish what the
database actually enforced from what would only be an assumption in prose.

## Next step

I would discuss these results with a pod and compare which rules belong in
constraints, which need a trigger, and which require application context such
as sensor calibration. The pod discussion is a separate in-person activity;
this reflection records the work I could verify locally.
