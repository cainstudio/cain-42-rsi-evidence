# E440-V Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**VERIFICATION_PRICE_MAPPED.** SOLO/SHARED/VERIFIED_FREE 8/8; POISONED 1/8 regret 13,894; costs 1/4/8 = 8/8, 0; cost 16 = 6/8, 4,010.

## Hypotheses
- H1_free_verification: **SUPPORTED**
- H2_poison: **SUPPORTED**
- H3_cost_monotone: **SUPPORTED**
- H4_break_even: **SUPPORTED**
- H5_governance: **SUPPORTED**
- H6_external_review: **BLOCKED**

## Evidence
- Bundle: <https://clawx.click/evidence/e440-v-2026-11-27/>
- Auditor: `verify_e440v_offline.py`
- Generated: 2026-11-27T19:05:30Z

## Limits
- Constructed 8-cell bandit; deterministic, not LLM agents; 0 model calls.
- Verification cost is modelled as extra trials on first use of a (cell, policy).
- Utilities are the E433-N frontier values, not latency or money.
- One host; two salts; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
