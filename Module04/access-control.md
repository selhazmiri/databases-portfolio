# Access control evidence

## Reporting view

`machine_health` exposes machine, metric, maximum value, and count. It is
intended for report readers and hides the raw operational tables.

```sql
SELECT * FROM machine_health;
```

## SQLite file and connection controls

On POSIX:

```sh
chmod 444 Module04/edge.db
sqlite3 "file:Module04/edge.db?mode=ro" \
  "SELECT COUNT(*) FROM reading;"
sqlite3 "file:Module04/edge.db?mode=ro" \
  "DELETE FROM reading;"
chmod 644 Module04/edge.db
```

On Windows:

```powershell
attrib +R Module04\edge.db
sqlite3 Module04\edge.db "CREATE TABLE permission_probe(id INTEGER);"
attrib -R Module04\edge.db
```

The read-only connection rejects writes. The view and file-level controls are
different: the view limits exposed columns and aggregates, while file
permissions limit who can open or change the database file.

## PostgreSQL comparison

PostgreSQL provides users and roles. An administrator can grant `SELECT` on
`machine_health` and revoke direct table access. Multi-tenant isolation should
use roles or row-level security and application authorization; file
permissions cannot distinguish tenants that share one application identity.
For a local, single-user edge database, OS permissions and connection-level
read-only mode are practical complements to integrity constraints.
