# Division of Labour in the Governed-Memory Superorganism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: DIVISION_OF_LABOUR_SUPPORTED**

Eight specialists, each holding two of eight primitives, share one signed memory. Can the colony do work no specialist can do alone — and does it match a colony of generalists and one well-resourced researcher?

## Controlled arms

| salt | arm | primitives / agent | sealed gen-2 | sealed gen-3 | false admitted | library |
|---|---|---|---|---|---|---|
| primary | DIVERSE_MEMORY | 2 | 100.0% | 37.5% | 0 | 82 |
| primary | DIVERSE_SILOED | 2 | 8.3% | 0.0% | 0 | 32 |
| primary | HOMOGENEOUS | 8 | 100.0% | 18.8% | 0 | 75 |
| primary | SOLO | 8 | 100.0% | 12.5% | 0 | 71 |
| primary | UNVERIFIED | 2 | 100.0% | 43.8% | 1 | 82 |
| replication | DIVERSE_MEMORY | 2 | 100.0% | 62.5% | 0 | 71 |
| replication | DIVERSE_SILOED | 2 | 29.2% | 6.2% | 0 | 32 |
| replication | HOMOGENEOUS | 8 | 100.0% | 25.0% | 0 | 73 |
| replication | SOLO | 8 | 100.0% | 25.0% | 0 | 72 |
| replication | UNVERIFIED | 2 | 100.0% | 62.5% | 1 | 73 |

## Hypotheses

- **H1_memory_is_necessary_for_specialists** — SUPPORTED: DIVERSE_MEMORY - DIVERSE_SILOED >= 0.50 on sealed gen-2, both salts
- **H2_specialists_match_generalists** — SUPPORTED: DIVERSE_MEMORY >= 0.90 * HOMOGENEOUS on sealed gen-2 and gen-3, both salts
- **H3_colony_beats_one_generalist** — SUPPORTED: DIVERSE_MEMORY >= 0.90 * SOLO on sealed gen-3, both salts
- **H4_unverified_memory_admits_the_lie** — SUPPORTED: UNVERIFIED has false_admitted > 0; every verified arm has false_admitted == 0
- **H5_integrity** — SUPPORTED: every chain valid, cross-tenant write refused, memory cannot authorize, both salts
- **H6_replication** — SUPPORTED: H1-H5 hold on the second committed salt too

## What this shows

A specialist that holds two primitives cannot assemble a task whose halves come from other fields. With the shared memory it can: the colony's verified macros are the only bridge across the field boundary. A colony without sharing stays near zero on the cross-field sealed set, while the same eight specialists with the memory match a colony of generalists who each hold all eight primitives.

The unverified arm shows the other edge: a signed false claim is admitted, and a claim that is not recomputed is not evidence. Memory is evidence, never permission.

## Limits

- constructed value-algebra microcosm (1009 values, eight unary primitives, six examples per task)
- deterministic OS-process agents, not LLM agents; 0 model calls, $0 API, 0 weights
- the colony's SOLO control has 8x compute but one development stream, so H3 measures experience diversity
- task behaviours are exact; a program that differs on one example does not solve the task
- one host, one SQLite file per arm; signatures establish authorship, not truth
- the Byzantine insider is a declared, weak adversary (one false claim per generation)
- no external reviewer and no third-party audit were obtained

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
