# E461-C Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**COUNTERFACTUAL_CREDIT_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Presence vs marginal for draco: **14 vs 2** (salt 1) and
  **14 vs 2** (salt 2).
- Marginal policy: **19** / **18** sealed tasks; uniform
  **13** / **11**; presence **12** / **13**;
  oracle **24** / **24**.
- The trusted self-claim solves **0** / **0** and is rejected on both salts.
- Memory: 280 signed entries per salt, chain intact, duplicate refused, tenant
  isolated, no authority, tamper detected, four-process drill.

## Hypotheses

- **H1_redundancy_is_not_contribution**: SUPPORTED
- **H2_marginal_beats_uniform**: SUPPORTED
- **H3_marginal_beats_presence**: SUPPORTED
- **H4_signed_claim_rejected**: SUPPORTED
- **H5_ledger_replays_and_grants_nothing**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e461-credit-ledger-2026-11-28/>
- Auditor: `verify_e461c_offline.py` (re-derives every primitive, library, target, credit and policy from the salts)
- Generated: 2026-11-28T14:32:48Z

## Limits

- Constructed permutation microcosm over Z/64; deterministic arithmetic, not LLM agents.
- The duplicate copies and the generation-1 needs are designed, so the redundancy gap is structural, not discovered.
- Credit is exact for this task class: a task is solved iff both four-step halves are present.
- The oracle arm knows the generation-1 need distribution and is an upper bound, not an achievable policy.
- Two salts on one host; the memory is one SQLite file per salt; external reviewer NOT OBTAINED.
- Not general RSI and not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
