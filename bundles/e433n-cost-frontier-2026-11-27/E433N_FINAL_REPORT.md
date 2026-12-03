# E433-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RETRIEVAL_COST_FRONTIER_SUPPORTED.** Across the 16-cell grid the measured exactness matches the closed-form rule for
every policy (H1), the cheapest exact policy matches the frontier (H2), union+hash dominates a full
scan where it is exact (H3), and the corners behave as stated (H4): g=3 is unrecoverable, f=3 with
g<3 needs a full scan. Replicated (H5).

## Evidence

- Bundle: <https://clawx.click/evidence/e433n-cost-frontier-2026-11-27/>
- Auditor: `verify_e433n_offline.py`
- Generated: 2026-11-27T18:28:42Z

## Limits

- Constructed retrieval microcosm: 256 records, 16-record buckets, one prefix match.
- Deterministic replicas; not LLM agents. Liars are the first f indexes and first g stores.
- Work counts index queries + payload inspections; hash computations are reported separately and not priced in wall-clock.
- g=3 is unrecoverable because no honest payload exists; a hash verifies, it cannot recreate.
- f=3 with g<3 is recoverable only by a full scan; the index provides no complete candidate set.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
