# Datasette Lite and sqlite-utils

## sqlite-utils pipeline

With the telemetry CSV generated, use:

```powershell
uv run sqlite-utils insert Module01\tour.db readings Module01\telemetry.csv --csv
uv run sqlite-utils schema Module01\tour.db
uv run sqlite-utils rows Module01\tour.db readings --csv
uv run sqlite-utils enable-fts Module01\tour.db readings machine
uv run sqlite-utils search Module01\tour.db readings cnc
```

The import command detects numeric columns by default. `schema` shows the inferred table,
`rows --csv` exports records, and full-text search makes the machine text
searchable. `sqlite-utils` is concise for command-line import and inspection;
the SQLite shell is clearest for direct SQL and shell-specific operations;
Python's `sqlite3` module is easiest to integrate into a reproducible
application pipeline with validation and bound parameters.

## Datasette Lite

Open [Datasette Lite](https://lite.datasette.io/) and load a local SQLite
database or a CSV. Run a query in the browser; it requires no local server.
Capture a screenshot if submitting this optional exercise's visual evidence.
