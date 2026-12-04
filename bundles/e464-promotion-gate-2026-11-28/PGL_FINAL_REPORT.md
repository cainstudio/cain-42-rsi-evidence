# PGL / E464-G Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PROMOTION_GATE_SUPPORTED** (preregistered; H1–H7 SUPPORTED, H8 external review BLOCKED).

- The ledger promoted **1200** and **1200** transient
  candidates across 400 campaigns each (3.00 per campaign).
- The gate refused **1200** and **1200** of them, and
  **13/13** and
  **7/7** null promotions.
- Certified material improvements: **3.373** and
  **3.365** per campaign, at a mean fresh-audit effect of
  **0.0995** and **0.0991**.
- Phantom share of promotions: **45.4%** and **45.4%**.
- Enforcement: ten conditions, one applied effect, one replay applied-then-refused, eight refusals with
  zero effects and typed reasons.
- Boundary: exact Pocock at alpha/40; achieved 0.00124846.

## Hypotheses

- **H1_transients_are_attractive**: SUPPORTED
- **H2_gate_refuses_transients**: SUPPORTED
- **H3_gate_refuses_null_luck**: SUPPORTED
- **H4_gate_keeps_real_discoveries**: SUPPORTED
- **H5_certified_effect**: SUPPORTED
- **H6_enforcement**: SUPPORTED
- **H7_governance**: SUPPORTED
- **H8_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e464-promotion-gate-2026-11-28/>
- Auditor: `verify_pgl_offline.py` (re-derives every campaign from the revealed salts; re-checks every enforcement row)
- Generated: 2026-11-28T16:26:37Z

## Limits

- Constructed 40-candidate world: 4 material (0.10), 3 transient (0.35 for four blocks then 0), 6 weak (0.03), 27 nulls.
- The colony is simulated; the gate uses the production cain.jit_capability issuer but not the full MCPGate network hop.
- The certificate issuer key is a study key; key custody and rotation are not solved here.
- Fresh audits use 1,024 trials; a transient can still pass by chance (about 0.07%).
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
