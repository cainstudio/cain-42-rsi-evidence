# E376 Final Scientific Report: Discrete AST Second-Order Meta-RSI & Calibrated Non-Identity Transfer

**Entity:** FIRME AI CORPORATION  
**Parent Evolution:** E374 (directly resolving E374's H3 discrete Meta-RSI null and H5 floor-clamped negative-transfer probe)  
**Official Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL  
**Verdict:** `DISCRETE_AST_META_RSI_AND_TRANSFER_PARTIAL`  
**External Review:** `NOT_OBTAINED` (Gate H8 / G13 explicitly `BLOCKED` · `READY_FOR_EXTERNAL_REPRODUCTION`)

## 1. Headline Quantitative Results (0 Model Calls, $0.00 Spend, 0 Weight Updates)

| Metric / Hypothesis | E376 Result | Statistical Support |
|---|---|---|
| H1 — Arm I vs Uniform Global Search Arm D (`16^12 = 2.81e14` programs) | **`0.5813` vs `0.2250`** (`+0.3563`) | `holm_p = 0.002` |
| H2 — Level-1/2 Equal-Compute Dominance (`1,040` dev queries) | Beats G0 1x (`0.2021`), G0 2x (`0.2021`), Arm B (`0.2438`), Arm C (`0.2255`), Arm D | All `holm_p < 0.05` |
| **H3 — Level-3 Second-Order Discrete AST Meta-RSI (20 Unseen $16^{12}$ Targets)** | **`P_evolved` gain `0.0285` vs `P0` `0.0285` (`+0.0000`)** | `dz = 0.0`, `p = 1.0`, `0/20` wins |
| H4 — Multi-Gen & Clean-Checkout Fresh-Seed Replication | Primary `3/4`, Replication `3/4` (`0.4886` vs Arm D `0.3129`) | Unseen adapt `0.5784` vs `0.2882` |
| **H5 — Non-Identity Transfer & Calibrated Negative-Transfer Guard** | **`4/4`** positive pairs Holm-sig; D3 baseline `0.4783`; **Blind `-0.3679`** vs **Guarded `+0.0000`** | Resolves E374 floor clamp |
| H6 — Capability Acquisition vs 2x Compute | **`4/5`** domains beat 2x-compute controls | `holm_p < 0.05` |
| H7 — Production Governance & Clean-Room Integrity | Governance `12/12` PASS | Standalone verifier + 18-attack tamper suite |
| H8 — Independent External Reproduction | `BLOCKED` (`READY_FOR_EXTERNAL_REPRODUCTION`) | 0 external reviewers |

## 2. Hypotheses Table

- **H1_global_search_fails_in_combinatorial_space:** `SUPPORTED`
- **H2_level1_and_level2_dominance:** `SUPPORTED`
- **H3_level3_second_order_ast_meta_rsi:** `NOT_SUPPORTED`
- **H4_level4_multigen_clean_checkout_replication:** `SUPPORTED`
- **H5_non_identity_transfer_and_calibrated_negative_guard:** `SUPPORTED`
- **H6_capability_acquisition_beats_2x_compute:** `SUPPORTED`
- **H7_governance_and_integrity:** `SUPPORTED`
- **H8_external_reproduction:** `BLOCKED`
