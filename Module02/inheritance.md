# Machine inheritance alternatives

The plant has common `Machine` attributes plus specialized CNC mill and
injection-molder attributes.

## Discriminator-column alternative

```sql
CREATE TABLE machine (
    machine_id INTEGER PRIMARY KEY,
    serial_no TEXT NOT NULL UNIQUE,
    site TEXT NOT NULL,
    installed DATE NOT NULL,
    machine_type TEXT NOT NULL CHECK (
        machine_type IN ('cnc_mill', 'injection_molder')
    ),
    axes INTEGER,
    max_rpm INTEGER,
    clamping_force_kn REAL,
    shot_size_g REAL,
    CHECK (
        (machine_type = 'cnc_mill'
         AND axes IS NOT NULL AND max_rpm IS NOT NULL
         AND clamping_force_kn IS NULL AND shot_size_g IS NULL)
        OR
        (machine_type = 'injection_molder'
         AND clamping_force_kn IS NOT NULL AND shot_size_g IS NOT NULL
         AND axes IS NULL AND max_rpm IS NULL)
    )
) STRICT;
```

Advantages: simple queries and a small schema.

Costs: subtype-specific columns may remain NULL and domain constraints become
complex.

## Separate-subtype alternative

```sql
CREATE TABLE machine (
    machine_id INTEGER PRIMARY KEY,
    serial_no TEXT NOT NULL UNIQUE,
    site TEXT NOT NULL,
    installed TEXT NOT NULL
) STRICT;

CREATE TABLE cnc_mill (
    machine_id INTEGER PRIMARY KEY REFERENCES machine(machine_id),
    axes INTEGER NOT NULL CHECK (axes > 0),
    max_rpm INTEGER NOT NULL CHECK (max_rpm > 0)
) STRICT;

CREATE TABLE injection_molder (
    machine_id INTEGER PRIMARY KEY REFERENCES machine(machine_id),
    clamping_force_kn REAL NOT NULL CHECK (clamping_force_kn > 0),
    shot_size_g REAL NOT NULL CHECK (shot_size_g > 0)
) STRICT;
```

Advantages: subtype attributes are strongly typed and forbidden on the wrong
subtype.

Costs: queries across all machines require joins or unions.

## Decision

Ship the separate-subtype model when the CNC and molder systems use materially
different fields and validation rules, because that makes invalid subtype data
harder to represent. A discriminator column is simpler for few stable optional
fields and mostly shared reporting, provided the domain constraints are tested.
