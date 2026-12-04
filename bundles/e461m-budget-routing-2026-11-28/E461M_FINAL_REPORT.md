# E461-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**BUDGET_AWARE_GOVERNED_ROUTING_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- The success-only policy solves **109.5 / 109.3** under the same 720-unit budget, against an oracle **219.5 / 221.4**.
- The cost-aware screen solves **203.5 / 208.8** — **92.7% / 94.3%** of the oracle — and beats the success-only policy by **93.9 / 99.4**.
- Cost per solve: screen **3.54 / 3.45**; success-only **6.57 / 6.59**.
- Budget discipline: max spend in any world **720** units; screen spends **720.0 / 720.0** of 720.
- Memory: 413 / 408 signed attempts; the policy replays exactly; chain, tenant, replay, tamper and no-authority probes pass.

## Hypotheses

- **H1_competence_wastes_budget**: SUPPORTED
- **H2_screen_recovers_oracle**: SUPPORTED
- **H3_screen_beats_competence**: SUPPORTED
- **H4_memory_required**: SUPPORTED
- **H5_budget_discipline**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e461m-budget-routing-2026-11-28/>
- Auditor: `verify_e461m_offline.py` (re-derives every world, every policy and every hypothesis from the revealed salts)
- Generated: 2026-11-28T14:34:09Z

## Limits

- Constructed four-family competence/cost world with a declared matrix, not LLM agents.
- Successes are deterministic draws from the committed salt; the cost matrix is fixed and known.
- The oracle knows the true success-per-cost ratio and is an upper bound, not an achievable policy.
- The screen samples the three cheapest cells; other screening rules and budget levels are not tested.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
