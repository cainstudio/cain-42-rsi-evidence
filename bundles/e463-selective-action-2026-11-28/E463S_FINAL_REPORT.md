# E463-S Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**SELECTIVE_GOVERNED_ACTION_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Calibrated **273.6** / **273.6** reward per world.
- Point estimate **272.7** / **270.0** (parity within 4); always act
  **182.0** / **181.8**.
- Catastrophes per world: calibrated **0.42** /
  **0.20**, mean **4.20** /
  **5.50**.
- Worst world: calibrated **256.7** / **256.2**,
  mean **222.4** / **231.8**.
- Memory: 1121 signed entries per salt, chain intact, duplicate
  refused, tenant isolated, no authority, tamper detected, four-process drill.

## Hypotheses

- **H1_always_act_is_unsafe**: SUPPORTED
- **H2_no_expected_cost**: SUPPORTED
- **H3_tail_control**: SUPPORTED
- **H4_catastrophes_cut**: SUPPORTED
- **H5_ledger_replays_and_grants_nothing**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e463-selective-action-2026-11-28/>
- Auditor: `verify_e463s_offline.py` (re-derives every table, policy, world and aggregate from the salts)
- Generated: 2026-11-28T15:16:59Z

## Limits

- Constructed four-family competence microcosm over deterministic draws, not LLM agents.
- The competence matrix and the catastrophic penalty are declared, so the tail is designed, not discovered.
- The colony acts through the designated specialist per family; the UCB arm is the only router tested.
- One fixed bound (one-sided 90% Wilson) and one fallback (0.55); other bounds, rates and costs are not tested.
- Two salts on one host; one SQLite file per salt; external reviewer NOT OBTAINED.
- Not general RSI and not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
