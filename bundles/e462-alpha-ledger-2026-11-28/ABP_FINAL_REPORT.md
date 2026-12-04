# ABP / E462-A Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_ALPHA_LEDGER_SUPPORTED** (preregistered; H1–H7 SUPPORTED, H8 external review BLOCKED).

- Ungoverned best-mean promotion: **45.7%** and
  **42.3%** false promotions.
- Fixed Bonferroni: **1.8%** /
  **1.8%**.
- Sequential halving (valid, same budget): **3.0%** /
  **2.5%** false, power
  **64.5%** / **63.8%**
  (uniform corrected arm: **15.3%** /
  **15.2%**).
- Peeking at a fixed boundary: **10.8%** /
  **10.0%**.
- Generation refresh vs ledger: **9.0%** /
  **8.0%** against
  **1.8%** /
  **0.8%**; ledger power
  **66.3%** / **65.3%**.
- Four independent local winners contain a null in **100%** /
  **100%** of campaigns.
- Held-out effect: **0.0672** /
  **0.0675** governed vs
  **0.0380** /
  **0.0401** ungoverned.

## Hypotheses

- **H1_ungoverned_promotes_noise**: SUPPORTED
- **H2_fixed_boundary_controls_error**: SUPPORTED
- **H3_adaptive_allocation_wins**: SUPPORTED
- **H4_optional_stopping_inflates**: SUPPORTED
- **H5_ledger_beats_refresh**: SUPPORTED
- **H6_heldout_effect**: SUPPORTED
- **H7_governance**: SUPPORTED
- **H8_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e462-alpha-ledger-2026-11-28/>
- Auditor: `verify_abp_offline.py` (re-derives every campaign from the revealed salts; recomputes each boundary's exact
  type-I error; re-verifies the audit memory chain)
- Generated: 2026-11-28T14:47:08Z

## Limits

- Constructed 40-candidate world with exactly one genuine improvement; deterministic draws from the committed salt.
- The colony is simulated; it is not an LLM or a live MCPGate deployment.
- The boundary is Bonferroni over 40 candidates, so it is conservative; a step-down or e-value procedure would be sharper.
- Held-out effects use 1,024 fresh trials per promoted candidate; they measure the promoted rule, not a business outcome.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
