# E392-A — final report

**DISAGREEMENT_AUDIT_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T18:41:43Z at `4f5531e9ee56d965999077602bd169b48f2d0792`.

## The rule

A fixed audit budget should be spent where the writer margin is smallest. A random sample certifies only the facts it touches; a disagreement-first audit touches the facts whose majority is cheapest to flip. Full audit is exact.

| policy | audits | false | true | unresolved |
|---|---|---|---|---|
| NONE | 0 | 5 | 15 | 0 |
| RANDOM_5 | 5 | 2 | 13 | 0 |
| DISAGREE_5 | 5 | 0 | 15 | 0 |
| AUDIT_ALL | 20 | 0 | 0 | 0 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_no_audit | SUPPORTED | NONE accepts the writer majority and gets 5/5 false facts wrong |
| H2_random_sample_misses | SUPPORTED | a 5-fact random audit leaves 2/5 false facts uncertified |
| H3_disagreement_audit | SUPPORTED | auditing the 5 smallest-margin facts leaves 0/5 false facts |
| H4_disagreement_beats_random | SUPPORTED | same 5 audits: disagreement 0 false vs random 2 |
| H5_full_audit | SUPPORTED | auditing every fact leaves 0 false facts |
| H6_replication | SUPPORTED | the replication salt repeats every count |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed facts and agents; deterministic keys from a study seed
- the lie is concentrated on 5 low-margin facts; a spread lie is not modelled
- the audit is a truthful reference, not a deployment oracle
- the store is a signed list, not the E380-M SQLite store
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the verifier recomputes signatures, chain, counts and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
