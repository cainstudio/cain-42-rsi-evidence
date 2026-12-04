# LSE Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**REGISTRY_LEASE_SUPPORTED** (preregistered). QUORUM 48 votes / 2%; LEASE 48 / 2%; STALE_LEASE 96 / 92%; HEAL_DEDUPE 4 / 0%.
Minority availability after expiry: LEASE 0%, STALE_LEASE 100%.
Stale admissions: LEASE 0, STALE_LEASE 48. Discarded on heal: 48.

## Hypotheses

- **H1_lease_closes_split_brain**: SUPPORTED
- **H2_staleness_is_measured**: SUPPORTED
- **H3_the_bug_looks_available**: SUPPORTED
- **H4_healing_must_reconcile**: SUPPORTED
- **H5_honest_control**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_limit_a_lease_cannot_make_the_minority_live**: LIMIT_CONFIRMED
- **H8_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/lse-registry-lease-2026-11-28/>
- Auditor: `verify_lse_offline.py` (re-derives every regime, vote, staleness, discard and the verdict)
- Generated: 2026-11-28T22:50:03Z

## Limits

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures lease and healing, not the research procedures.
- The lease is modelled in rounds; the drill uses a real per-node lease table, not a wall-clock distributed lease.
- The partition is a fixed split of nodes and roots, not a network; the minority side's honest work is not modelled.
- STALE_LEASE is a bug model: a minority that ignores expiry looks available and double-admits.
- HEAL_DEDUPE models a global dedupe at heal; it discards the duplicate run assignments, not the underlying runs.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
