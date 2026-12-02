# Module 2 study log

## References and concepts

| Source | Concept understood |
|---|---|
| [SQLite foreign-key documentation](https://sqlite.org/foreignkeys.html) | SQLite foreign-key enforcement is connection-local |
| [Entity–relationship model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model) | Entities, attributes, relationships, and cardinality |
| [Crow's-foot notation](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model#Crow's_foot_notation) | A crow's foot identifies the many side |
| [First normal form](https://en.wikipedia.org/wiki/First_normal_form) | Atomic values and repeated facts belong in rows or tables |
| [Pydantic](https://docs.pydantic.dev/) | Application input can be validated before database writes |
| [SQLAlchemy Core](https://docs.sqlalchemy.org/) | Python table metadata can compile to SQL DDL |

## Search log

| Search | Finding | Source |
|---|---|---|
| SQLite stored date as text | `TEXT` can display an ISO date without enforcing a date domain | SQLite data types documentation |
| Natural key vs surrogate key | Surrogate IDs support stable foreign keys; unique natural keys prevent duplicates | Wikipedia key references |
| SQLAlchemy SQLite generated DDL | Foreign keys and unique constraints should be named explicitly | SQLAlchemy table documentation |

## Remarkable findings

- `RANDOM-NAME` has a syntactically valid machine name but no valid installed
  date.
- Job 3 refers to machine `cnc-05`, which has no row in `machine`.
- Part `P-1003` is repeated, even though it represents one natural part key.
- `P-1001,P-1002` cannot be interpreted as one foreign-key value.
- The legacy schema contains no declared primary or foreign keys.

## LLM verification

### 1. Schema-to-model prompt

Prompt: “Read this legacy maintenance schema and identify intended entities,
attributes, and relationships.”

The answer suggested Machine, Part, MaintenanceJob, Technician, and a hidden
m:n list. I verified this by counting distinct machine names and observing
that job 1 contains two comma-separated part numbers.

### 2. Cardinality prompt

Prompt: “How would you prove the machine-to-job and job-to-part
cardinalities?”

The answer proposed counts and join queries. I verified machine-to-job counts
from `maint_job` and proved the m:n list by showing that a direct equality join
loses job 1.

### 3. Natural-key prompt

Prompt: “Should `serial_no` or `machine_id` identify a machine?”

The answer favored a surrogate `machine_id` plus a unique `serial_no`. This
is appropriate because the real serial may be corrected or imported, while
the database relationship should remain stable.

## Two best ER sketches

1. **Crow's-foot maintenance model:** clearest at showing one machine to many
   jobs and the m:n job-part junction.
2. **Redrawn EER machine hierarchy:** clearest at separating shared machine
   attributes from CNC and molder subtype attributes.

## Four relationship sketches

1. **One-to-one:** `MACHINE -- NAMEPLATE` with `machine_id` as a unique foreign
   key on nameplate.
2. **One-to-many:** `MACHINE -- MAINTENANCE_JOB` with `machine_id` on the job
   side.
3. **Many-to-many:** `MAINTENANCE_JOB -- JOB_PART -- PART`, with the
   composite key `(job_id, part_no)`.
4. **Inheritance:** `MACHINE` is generalized into `CNC_MILL` and
   `INJECTION_MOLDER`; their subtype keys reference `MACHINE`.

## Agreed pod learning

An ER diagram communicates intended relationships, but its claims need
corroborating data counts and SQL checks. An application contract and database
constraints belong together: Pydantic rejects malformed input early,
SQLAlchemy/SQLite still protects the data boundary, and the natural-key
uniqueness remains explicit.
