# Datasette Notes

Start the local server from the repository root:

```powershell
uv run datasette Module01\telemetry.db --host 127.0.0.1 --port 8001
```

Useful pages:

- Table: `http://127.0.0.1:8001/telemetry/readings`
- Filtered table: `http://127.0.0.1:8001/telemetry/readings?machine=cnc-02`
- Filtered CSV: `http://127.0.0.1:8001/telemetry/readings.csv?machine=cnc-02`
- JSON table API: `http://127.0.0.1:8001/telemetry/readings.json?_size=5`
- Query API: `http://127.0.0.1:8001/telemetry.json?sql=SELECT%20machine%2C%20COUNT(*)%20AS%20n%20FROM%20readings%20GROUP%20BY%20machine`

The installed Datasette 0.65.5 returned `no such table: -` for the
workbook's `/telemetry/-/query` path, so use the working SQL JSON API
`/telemetry.json?sql=...` for the query exercise. Its response includes the
query result as JSON. The verified grouped count query returned 57,600 rows
for each machine. Facets are requested with `?_facet=machine`.

The CSV endpoint returns the current page (100 rows by default). The
included [cnc-02.csv](./cnc-02.csv) is a saved filtered export containing 100
`cnc-02` rows; it is a sample page, not all 57,600 machine readings.

The server can be stopped with `Ctrl+C`. Keep it bound to `127.0.0.1` for
local-only work; do not bind to `0.0.0.0` unless sharing on a trusted network
is intentional. Capture a browser screenshot and save an exported CSV if
submitting visual evidence. The table, CSV, facet, and JSON endpoints were
verified locally with HTTP 200 responses.
