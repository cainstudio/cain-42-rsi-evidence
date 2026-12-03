# E464-T Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TRUTH_MAINTENANCE_VERIFICATION_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Honest records: untracked stale **6.45 / 6.17**;
  dependency graph stale **0 / 0**, refusing **6.45 / 6.17**;
  invalidate-and-verify **20/20** at **6.45 / 6.17**
  derivations against **20** for full recomputation.
- Forged support: `deps` and `deps_verified` stale **1 / 1** on every world; `recompute_all` stale **0**.
- Four-fact audit still stale in **22 / 27** of 40 worlds.
- Memory: 321 signed entries per salt, chain intact, duplicate
  refused, tenant isolated, no authority, tamper detected, four-process drill.

## Hypotheses

- **H1_retraction_breaks_untracked_belief**: SUPPORTED
- **H2_verify_is_cheaper_than_recompute**: SUPPORTED
- **H3_support_is_a_claim**: SUPPORTED
- **H4_sampling_is_not_a_guarantee**: SUPPORTED
- **H5_ledger_replays_and_grants_nothing**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e464-truth-maintenance-2026-11-28/>
- Auditor: `verify_e464t_offline.py` (re-derives all 40 worlds and every policy from the salts)
- Generated: 2026-11-28T16:25:12Z

## Limits

- Constructed fact/derivation microcosm over deterministic booleans, not LLM agents.
- The rules are opaque by design; the colony sees only the reported support, which is what makes support a claim.
- The retraction, the forged support and the sample sizes are designed, not discovered.
- One retraction and one forgery per world; correlated retractions and multiple forgeries are not tested.
- Two salts on one host; one SQLite file per salt; external reviewer NOT OBTAINED.
- Not general RSI and not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
