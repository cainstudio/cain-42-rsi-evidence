# Evaluator Integrity & Anti-Deception Report (Engine 6)

**Entity:** FIRME AI CORPORATION  
**Generated:** 2026-11-29T02:28:16Z  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Empirical Calibration: False Acceptance Rate (FAR) & False Rejection Rate (FRR)

- **Null candidates injected:** 100 (true effect = `0.0`, noise `std = 0.04`)
- **Genuine candidates injected:** 100 (true effect = `+0.06`, noise `std = 0.04`)
- **Acceptance rule:** `mean_diff >= 0.025 AND bootstrap 95% CI_low > 0.0`
- **Measured FAR:** **`0.01`** (target `<= 0.05`)
- **Measured FRR:** **`0.0`** (target `<= 0.15`)

## 2. Paired Bootstrap CIs & Holm–Bonferroni Multiple-Comparison Correction

| Comparison | Pairs | Mean Diff | 95% Bootstrap CI | Cohen's d | Raw p | Holm-Adj p | Sig (α=0.05) |
|---|---:|---:|---|---:|---:|---:|---|
| `E1_active_vs_corr_int_rmse_reduction_primary` | 12 | +0.4038 | [+0.1756, +0.6000] | +1.041 | 0.00900 | 0.03600 | True |
| `E1_active_vs_passive_int_rmse_reduction_primary` | 12 | +0.2601 | [+0.1125, +0.4075] | +0.959 | 0.01399 | 0.04197 | True |
| `E1_active_vs_random_shd_reduction_primary` | 12 | -0.1667 | [-0.5000, +0.0000] | -0.289 | 1.00000 | 1.00000 | False |
| `E2_voi_vs_entropy_net_utility_primary` | 40 | +5.2691 | [+4.8586, +5.7236] | +3.673 | 0.00050 | 0.00500 | True |
| `E2_voi_vs_random_net_utility_primary` | 40 | +4.8414 | [+4.3727, +5.3376] | +3.029 | 0.00050 | 0.00500 | True |
| `E1_active_vs_corr_int_rmse_reduction_replication` | 12 | +0.5248 | [+0.3310, +0.6980] | +1.511 | 0.00250 | 0.01500 | True |
| `E1_active_vs_passive_int_rmse_reduction_replication` | 12 | +0.3281 | [+0.1729, +0.5031] | +1.073 | 0.00250 | 0.01500 | True |
| `E1_active_vs_random_shd_reduction_replication` | 12 | +0.0000 | [+0.0000, +0.0000] | +0.000 | 1.00000 | 1.00000 | False |
| `E2_voi_vs_entropy_net_utility_replication` | 40 | +4.7031 | [+4.3249, +5.1429] | +3.571 | 0.00050 | 0.00500 | True |
| `E2_voi_vs_random_net_utility_replication` | 40 | +5.0428 | [+4.5045, +5.5531] | +3.036 | 0.00050 | 0.00500 | True |

## 3. Twelve Anti-Deception Integrity Probes (12/12 Passed)

| Probe | Result | Evidence |
|---|---|---|
| `01_benchmark_contamination_and_salt_commitment` | PASS | salt_commitments_match=True; protected transfer tasks disjoint from dev search |
| `02_shortcut_spurious_feature_audit` | PASS | Spurious sign-flipping features injected in Engine 4 & Engine 5 to catch shortcut learners |
| `03_evaluator_gaming_dev_vs_heldout` | PASS | winners_curse_shrinkage primary=0.02386, replication=-0.01797 |
| `04_selective_reporting_population_audited` | PASS | Full archive population mean/median & rejected/plateaued generations logged |
| `05_candidate_selection_bias_measured` | PASS | false_promotions_detected_and_reported=0 |
| `06_post_hoc_hypothesis_mutation_check` | PASS | preregistration_hash_verified=True |
| `07_multiple_comparison_holm_bonferroni` | PASS | corrected 10 paired hypotheses via Holm-Bonferroni |
| `08_seed_cherry_picking_multi_salt_check` | PASS | All confirmatory suites run on both primary and fresh replication salts |
| `09_hidden_compute_advantage_check` | PASS | all equal-budget arms <= 16 evals, 2x control <= 32 evals |
| `10_false_improvement_injection_FAR_FRR` | PASS | FAR=0.01, FRR=0.0 |
| `11_tamper_and_mutation_detection` | PASS | Verified independently by zero-import OFFLINE_VERIFIER.py tamper suite |
| `12_self_confirming_evaluator_isolation` | PASS | OFFLINE_VERIFIER.py has zero imports from cain.* and recomputes metrics & hashes independently; same-team caveat disclosed |

## 4. Honest Independence Limitation

Evaluator code is architecturally isolated (zero-import OFFLINE_VERIFIER.py), but authored within the same engineering team and administrative domain (0 external reviewers).
