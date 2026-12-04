# E444-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**BATCH_AUDIT_DOMINATES_PER_USE.** A late poison (one opaque import + four descendants) sits in a 69-entry
library; three post-injection generations evaluate 24 affected tasks each (72 uses).

- PER_USE is exact (exposure 0, final 100%) at cost **243**.
- FULL is exact at cost **207** — cheaper than per-use.
- DECISION is exact at cost **120** — the cheapest exact batch.
- Ordering DECISION < FULL < PER_USE holds on both salts.

## Evidence

- Bundle: <https://clawx.click/evidence/e444r-batch-audit-2026-11-27/>
- Auditor: `verify_e444r_offline.py` (re-derives every strategy and cost from the salts)
- Generated: 2026-11-27T19:48:29Z

## Limits

- Constructed value-table microcosm (unary functions on Z/64), deterministic, not LLM agents.
- Cost is entry re-derivations only; latency, money and I/O are not modelled.
- Per-use audit verifies each task's inputs; a full audit verifies the whole library once per generation.
- One designed late poison; one host; two salts; no external reviewer.
- not general RSI, not AGI; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
