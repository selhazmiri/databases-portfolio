# Reflection 2

## Take-away

The main lesson is that an ER diagram is a data contract, not just a drawing. Primary keys, foreign keys, uniqueness, and realistic data types must enforce the relationships and rules hidden in a legacy schema.

## What was good?

Reconstructing the machine, part, maintenance job, technician, and job-part entities made cardinalities and junction-table needs concrete. It was good to see the complete chain from legacy evidence to a corrected ER model, SQLAlchemy/Pydantic data contract, and SQL schema.

## What was difficult?

The difficult part was identifying data-quality defects and distinguishing observed facts from assumptions. Duplicate natural keys, orphan jobs, invalid text prices, unusual dates, and repeated part lists required careful checks. Normalisation also required deciding which attributes truly depend on the job, machine, or part.

## Exploration and show stoppers

I explored inheritance for CNC mills and injection moulders and separated shared machine attributes from subtype attributes. The data-contract work was particularly useful because it showed two enforcement layers: Pydantic/SQLAlchemy can reject input early, while database constraints protect data even when another application writes it.

## Interaction with peers and instructors

I discussed the legacy evidence with teammates and compared Mechatronics and Industrial Engineering interpretations. Their questions helped confirm that traceable relationships are needed for maintenance history, inventory, and operational decisions.

## How did you verify AI suggestions?

I tested AI-assisted schema and query suggestions against the legacy tables, using counts and foreign-key results rather than accepting the generated DDL. I checked that jobs referred to existing machines, duplicate serial or natural keys were not hidden, and junction-table rows represented one valid job-part association. Where an AI suggested a simpler schema, I compared it with the real cardinalities before accepting it.

## Help and extra work

Teammates helped review cardinalities and identify integrity defects. I contributed to the schema analysis and validated that the corrected model and constraints matched the maintenance use cases. The work would have been weaker without rerunning queries after each correction.
