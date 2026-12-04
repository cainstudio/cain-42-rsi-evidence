# E452-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**COLONY_VOTE_RECEIPT_SUPPORTED.** Unsigned 0/8; signed 8/8;
40/40 attacks rejected; replicated.

## Evidence

- Bundle: <https://clawx.click/evidence/e452n-colony-vote-receipt-2026-11-27/>
- Auditor: `verify_e452n_offline.py`
- Generated: 2026-11-27T22:30:04Z

## Limits

- Constructed vote microcosm: 8 records, 3 agents, a fixed accept/hold/reject rule.
- Deterministic Ed25519 signatures, not LLM agents.
- The receipt binds a record and a vote; it does not bind the truth of the agents' reasons.
- Five attack shapes are tested; others (e.g. key substitution, clock) are not.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
