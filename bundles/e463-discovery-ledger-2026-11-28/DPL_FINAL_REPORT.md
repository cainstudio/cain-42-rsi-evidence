# DPL / E463-D Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**DISCOVERY_LEDGER_SUPPORTED** (preregistered; H1–H8 SUPPORTED, H9 external review BLOCKED).

- Stop-at-first uses **57.4** / **56.2**
  of 160 blocks and finds **0.967** / **0.961**
  material improvements.
- Continue-and-promote finds **3.301** / **3.337**
  at **2.56%** / **2.11%** null promotions.
- At least two material improvements in **99.1%** /
  **98.7%** of campaigns.
- Pilot-and-concentrate: **2.850** / **2.911**
  at **128.1** / **128.2** blocks — below
  the simple continue policy.
- Held-out effect **0.0938** / **0.0940**.
- Boundary: exact Pocock at alpha/40 = 0.00125; achieved **0.00124846** (salt 1).

## Hypotheses

- **H1_single_winner_wastes_budget**: SUPPORTED
- **H2_discovery_engine_finds_more**: SUPPORTED
- **H3_error_still_controlled**: SUPPORTED
- **H4_multiple_per_campaign**: SUPPORTED
- **H5_near_oracle**: SUPPORTED
- **H6_refinement_adds_nothing**: SUPPORTED
- **H7_heldout_effect**: SUPPORTED
- **H8_governance**: SUPPORTED
- **H9_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e463-discovery-ledger-2026-11-28/>
- Auditor: `verify_dpl_offline.py` (re-derives every campaign from the revealed salts; recomputes the boundary's exact
  type-I error; re-verifies the audit memory chain)
- Generated: 2026-11-28T15:15:22Z

## Limits

- Constructed 40-candidate world: four material (0.10), six weak (0.03), thirty nulls; deterministic draws from the committed salt.
- The colony is simulated; it is not an LLM or a live MCPGate deployment.
- The boundary is Bonferroni over 40 at an exact Pocock shape, so it is conservative.
- Held-out effects use 1,024 fresh trials per promoted candidate and measure the promoted rule only.
- The pilot policy is one fixed design (one block, top eight); other refinements are not tested.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
