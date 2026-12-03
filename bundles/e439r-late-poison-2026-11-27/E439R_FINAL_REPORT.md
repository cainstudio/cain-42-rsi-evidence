# E439-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**POST_ADMISSION_AUDIT_AND_ROLLBACK_SUPPORTED.** The library is built clean (G0 36, G1 16, G2 12); one opaque import is added
after admission, plus four descendants. Three post-injection generations evaluate 24 affected
tasks each (72 uses).

- NONE: **72** wrong uses, final **0%**, false usable **2**.
- EVERY: **0** wrong uses, detection before the first use, final **100%**, false 0.
- EVERY2: **24** wrong uses (one generation), final **100%**, false 0.
- ON_FAILURE: **1** wrong use, final **100%**, false 0.

Replicated on both salts (H5).

## Evidence

- Bundle: <https://clawx.click/evidence/e439r-late-poison-2026-11-27/>
- Auditor: `verify_e439r_offline.py` (re-derives every schedule, exposure and hypothesis from the salts)
- Generated: 2026-11-27T19:06:14Z

## Limits

- Constructed value-table microcosm (unary functions on Z/64), deterministic, not LLM agents.
- The late poison is one designed opaque import; not an optimal adversary.
- The audit is a full re-derivation after admission; real audits may be sampled.
- Exposure counts post-injection task evaluations, not wall-clock or real-world actions.
- One host; two salts; no external reviewer and no third-party audit.
- not general RSI, not AGI; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
