# Mermaid ER lab

## 1. Curated diagrams

### Good: maintenance model

The maintenance model makes its associative entity explicit.

```mermaid
erDiagram
    MACHINE ||--o{ MAINTENANCE_JOB : has
    MAINTENANCE_JOB ||--o{ JOB_PART : contains
    PART ||--o{ JOB_PART : used_in
```

It teaches why m:n relationships need a junction table.

### Strange: ternary maintenance event

```mermaid
erDiagram
    JOB ||--o{ JOB_PART_TECH : documents
    TECHNICIAN ||--o{ JOB_PART_TECH : performs
    PART ||--o{ JOB_PART_TECH : replaces
```

It looks efficient but conflates a job-part line with technician assignment.
A separate technician foreign key on the job is usually clearer.

### Wrong/confusing: name-based relationship

```mermaid
erDiagram
    MAINTENANCE_JOB ||--o{ MACHINE : machine_name
```

This is structurally misleading because machine names are not declared keys.
It invents a relationship that could join accidentally or fail after a rename.

## 2. Schema-to-diagram round trip

The corrected SQLAlchemy model produces `machine`, `maint_job`, `part`, and
`job_part`. A schema-to-diagram conversion should show:

- `machine` 1:N `maint_job`
- `maint_job` 1:N `job_part`
- `part` 1:N `job_part`
- `maint_job` M:N `part`

The legacy `parts_used` text column must not become a declared relationship:
there is no foreign key and the comma-separated job 1 would be invisible to
a direct join.

## Diagram-to-schema round trip

The junction-table Mermaid above was converted to SQL with a composite primary
key and foreign keys. The round trip preserved the entities and the two
required relationships. It did not preserve every constraint: an LLM can invent
`quantity`, `technician_name`, or unique conditions that are business rules,
not facts proven by the legacy database.

## 3. Cardinality overuse

An ER cardinality of 1:4 is usually not a general cardinality. It is a domain
constraint: a specific vehicle may require four wheels, while a trailer or
truck can differ. Model the vehicle-wheel relationship as 1:N and enforce
exactly four through application or SQL rules only when the business rule is
real. The database's general relationship remains a relationship; its count is
a domain rule.

## 4. Inheritance overuse

Mermaid's `erDiagram` cannot express the full EER generalization. A
`classDiagram` or prose is needed. Inheritance is overused when a one-row
customer can also be an employee or student and subtype tables create more
joins than insight. A validated `person_type` column with a small set of
shared attributes is simpler. Separate CNC and injection-molder tables are
more justified because their extra attributes differ and have different
mandatory constraints.

## 5. Best find

The maintenance m:n junction model is the most useful example. Its
illustrative value is that it exposes the hidden join rule that the legacy
comma-separated text field does not implement.
