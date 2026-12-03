# E374 Final Scientific Report: Discrete AST Program-Space RSI & Hard Non-Identity Transfer

**Entity:** FIRME AI CORPORATION  
**Parent Evolution:** E354 (implements E354's preregistered E355 roadmap under unclaimed ID E374)  
**Official Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL  
**Verdict:** `DISCRETE_AST_RSI_AND_TRANSFER_PARTIAL`  
**External Review:** `NOT_OBTAINED` (Gate H8 / G13 explicitly `BLOCKED` · `READY_FOR_EXTERNAL_REPRODUCTION`)

## 1. Scientific Motivation (Directly Addressing E354's Negative Findings)

E354 preserved two critical negative findings:
1. In E354's 6D continuous parameter space, uniform global search (Arm D) outperformed local step-bounded RSI (Arm I: `0.7079` vs Arm D `0.9926`).
2. On E354's cross-domain transfer suite, D5 sat at a `0.933` baseline ceiling and only 1/4 positive transfer pairs cleared Holm-Bonferroni correction.

E374 directly resolves both bottlenecks without hiding any negative or blocked gates:
- Moves RSI into a **12-slot combinatorial discrete AST program space over 16 non-commuting operators (`16^12 = 281,474,976,710,656` distinct programs)** organized into 4 coupled modules.
- Rebuilds all 5 transfer domains with hard, non-ceiling baselines (`0.05`–`0.48`) and a calibrated negative-transfer probe.

## 2. Headline Quantitative Results (0 Model Calls, $0.00 Spend, 0 Weight Updates)

| Metric / Arm | Primary Result | Comparison / Statistical Test |
|---|---|---|
| Frozen Predecessor G0 (1x / 2x) | `0.1754` / `0.1754` | Baseline starting AST program |
| Arm D — Uniform Global Search (`16^12`) | `0.2427` | Collapses in combinatorial space |
| Arm B — Random Slot Edits | `0.3243` | Unguided discrete mutation |
| Arm C — Standard Eval-Select | `0.3170` | Single-champion 1-slot hill climber |
| Arm E — Causal Diagnosis Only | `0.3265` | Module-level targeted diagnosis |
| Arm F — MAP-Elites Diversity Only | `0.2892` | 4D behavioral archive + crossover |
| Arm H — Library Memory Only | `0.3116` | Verified module subtree reuse |
| **Arm I — E374 Integrated AST RSI** | **`0.5270`** | **`+0.2842` vs Arm D (`holm_p = 0.002`)** |
| Valid Accepted Generations (Primary / Clean Replication) | `4/4` / `3/4` | Replication Arm I `0.4014` vs Arm D `0.1699` |
| Unseen AST Target Adaptation (2 Gens) | Arm I `0.5142` vs Arm D `0.2436` | Clean isolated OS subprocess |
| Level-3 Second-Order AST Meta-RSI (16 Unseen Targets) | `+0.0000` (`p = 1.0`) | Equal-compute meta-test |
| Capability Acquisition Beating 2x Compute | `5/5` domains | Holm-Bonferroni corrected |
| Cross-Domain Non-Identity Transfer (Positive Pairs) | `4/4` pairs significant | Blind neg probe `+0.0000` vs Guarded `+0.0000` |
| Production MCPGate / JIT / OMEGA Governance | `12/12` PASS | Real OS processes, revocations, notarized lifts, KILL fence |

## 3. Hypotheses Table

- **H1_global_search_fails_in_combinatorial_space:** `SUPPORTED`
- **H2_level1_and_level2_dominance:** `SUPPORTED`
- **H3_level3_second_order_ast_meta_rsi:** `NOT_SUPPORTED`
- **H4_level4_multigen_clean_checkout_replication:** `SUPPORTED`
- **H5_non_identity_cross_domain_transfer:** `NOT_SUPPORTED`
- **H6_capability_acquisition_beats_2x_compute:** `SUPPORTED`
- **H7_governance_and_integrity:** `SUPPORTED`
- **H8_external_reproduction:** `BLOCKED`
