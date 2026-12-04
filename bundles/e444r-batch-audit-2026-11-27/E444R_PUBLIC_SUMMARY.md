# E444-R — Batch audit dominates per-decision audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `BATCH_AUDIT_DOMINATES_PER_USE`.** E441-R failed its "decision audit is under half" hypothesis. This
study prices the remaining option: re-derive the whole library once per generation, audit only the
entries the decisions use, or verify the inputs of every decision.

| strategy | audit cost | exposed uses | final affected |
|---|---|---|---|
| NONE | 0 | 72 | 0% |
| DECISION | **120** | 0 | 100% |
| FULL | **207** | 0 | 100% |
| PER_USE | **243** | 0 | 100% |

All three checking strategies are exact. The cost order is **DECISION < FULL < PER_USE**:
verifying every decision costs the sum of its fan-in (72 uses), which is larger than
re-deriving the 69-entry library once per generation.

**The rule:** when one batch is smaller than the total fan-in of the actions, audit the batch.
Per-decision verification is safer to reason about but more expensive here.
