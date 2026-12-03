# E440-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PARTIAL.** Honest 100%; trusting the poison 0%;
sampling 25% 25%; decision re-verification 100% at
80 trials (honest 80); no memory 69%.
H1–H4 and H6 supported; **H5 not supported** (no-memory above the 0.60 gate), so the verdict is PARTIAL.

## Evidence

- Bundle: <https://clawx.click/evidence/e440n-denial-of-experiment-2026-11-27/>
- Auditor: `verify_e440n_offline.py`
- Generated: 2026-11-27T19:05:13Z

## Limits

- Constructed microcosm: 16 fault cells x 5 policies; a trial is deterministic.
- Deterministic agents, not LLM agents. The poison is one false 'done' record per cell.
- The decision defence re-runs only the inherited record that is the sole evidence for skipping an arm.
- Re-running costs a trial; the study prices it in trials, not wall-clock.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
