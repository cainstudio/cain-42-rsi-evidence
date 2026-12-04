# E441-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PARTIAL.** A late poison is present (one opaque import + four descendants; 69 entries).
Three post-injection generations evaluate 24 affected tasks each (72 uses).

- HASH: never detects the coherent false table; final **0%**, false usable 2.
- SPOT1: one random entry per generation; missed on both salts; final 0%, exposure 72.
- FULL: detects at generation 3, exposure 0, final 100%, cost 69.
- DECISION: detects at generation 3, exposure 0, final 100%, cost **43** — 38% cheaper
  than FULL, but above the preregistered "half" threshold because the 24 decisions use most of the library.

H1–H3 and H5 are supported; **H4 is NOT_SUPPORTED** (the decision set is not narrow). Replication agrees.

## Evidence

- Bundle: <https://clawx.click/evidence/e441r-semantic-audit-2026-11-27/>
- Auditor: `verify_e441r_offline.py` (re-derives every strategy, exposure and hypothesis from the salts)
- Generated: 2026-11-27T19:16:06Z

## Limits

- Constructed value-table microcosm (unary functions on Z/64), deterministic, not LLM agents.
- The poison is one designed opaque import with four descendants; not an optimal adversary.
- A hash check is modelled as unable to see a coherent but false table, which is the point.
- SPOT1 inspects one uniformly random entry per generation; other sample sizes are not tested.
- Exposure counts task evaluations, not wall-clock or real-world actions; one host; two salts.
- not general RSI, not AGI; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
