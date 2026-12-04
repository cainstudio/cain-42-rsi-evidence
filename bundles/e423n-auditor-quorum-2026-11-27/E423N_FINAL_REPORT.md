# E423-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NEGATIVE_KNOWLEDGE_AUDITOR_QUORUM_SUPPORTED.** With one false counterexample from a declared insider, a single trusted
witness loses the truth; one auditor loses it when the auditor colludes; two unanimous auditors
survive one colluder and fail two; three unanimous auditors survive two. Every audited arm keeps
clean-world capability and the audit costs 1.43% of the
isolated row reads.

## Evidence

- Bundle: <https://clawx.click/evidence/e423n-auditor-quorum-2026-11-27/>
- Auditor: `verify_e423n_offline.py`
- Generated: 2026-11-27T15:56:01Z

## Limits

- Constructed microcosm: 3-term DNF over 8 boolean features, 96 candidates, four disjoint 64-row shards.
- Deterministic agents with study-derived Ed25519 keys; NOT LLM agents.
- The four shards cover the input space, so clean-world capability is saturated; the measured axis is AUDIT SOUNDNESS and cost, not capability.
- One false counterexample per poisoned episode; colluders are declared and chosen worst-case (they are placed first in the auditor order).
- Auditors re-read the witness row directly; a deployment needs an independent oracle, and the auditor set is assumed to contain at most c colluders.
- Majority-3 and unanimous-2 have the same tolerance (one colluder) at different cost; unanimous-3 tolerates two.
- One host, one SQLite file; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
