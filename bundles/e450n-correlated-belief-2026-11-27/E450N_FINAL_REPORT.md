# E450-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CORRELATED_BELIEF_TRAP_SUPPORTED.** Shared memory: 0.0% accepted, 100% agreement, 100% false
denials. Independent memories: 24.8% accepted, 24.2%
false denials, 51.0% holds. Shared + re-verify: 100.0%.

## Evidence

- Bundle: <https://clawx.click/evidence/e450n-correlated-belief-2026-11-27/>
- Auditor: `verify_e450n_offline.py`
- Generated: 2026-11-27T21:45:00Z

## Limits

- Constructed microcosm: 8 valid records, a poison that falsely marks them invalid, two voters.
- Deterministic simulation, not LLM agents; the shared memory is the same store by construction.
- The independent arm's per-record mis-mark rate is p=0.5; other rates are not tested.
- The audit arm re-reads the signed truth, which is an oracle assumption.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
