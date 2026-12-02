# Reflection 3

## Take-away

Writing SQL is only one step; I should verify generated SQL against the requirement, inspect its plan, measure its performance, and protect every parameterised boundary. Correctness and security are not conclusions based on whether the SQL merely runs.

## What was good?

The module connected relational algebra, SQL, query plans, and benchmarks. It was especially useful to compare predicted plans with observed plans and to prove an index's value by timing and plan evidence instead of by assumption.

## What was difficult?

Translating a natural-language requirement into relational algebra and then SQL was challenging because filtering, grouping, and join order can change the result. The benchmark was also sensitive to setup details, so I had to keep the baseline and indexed queries comparable.

## Exploration and show stoppers

The injection drill was both difficult and valuable. I tested why quote escaping is unsafe and replaced string construction with parameterised queries. I also explored an index that did not improve the plan and learned that an added index is not automatically useful.

## Interaction with peers and instructors

I compared plan interpretations with teammates and discussed which filters and joins should occur first. Peer review helped me question small logical differences that could have changed an aggregate result.

## How did you verify AI suggestions?

I checked generated SQL against relational algebra and the table schema, then ran `EXPLAIN QUERY PLAN` and sample queries. I verified output using known data and compared joins and aggregates with an independently written expression of the requirement. I also tested the injection example with parameterised SQL and confirmed that malicious text remained data rather than code.

## Help and extra work

Teammates gave feedback on query semantics and benchmark setup. I helped review the plan and injection evidence and documented which index actually reduced work. The extra value came from reporting measurements and rejected SQL, not only from saying that optimisation or parameterisation should work.
