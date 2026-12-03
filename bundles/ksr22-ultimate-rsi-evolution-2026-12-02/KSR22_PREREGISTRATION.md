# CAIN-42 KSR-22 Preregistration — KSR-22-ULTIMATE-RSI-EVOLUTION

- **Organization:** FIRME AI CORPORATION
- **System:** CAIN-42
- **Mission:** KSR-22
- **Public Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
- **Frozen At:** `2026-12-02T10:36:28Z`
- **Preregistration SHA-256 (`KSR22_HYPOTHESES.json`):** `20194083a23331557e124b73e7fec38c4edf1d7fdaa2383fd3e0d6ab406d9a98`

## 1. Exploratory vs. Confirmatory Separation

- **Exploratory Salt:** `ksr22-exploratory-pilot-2026-12-02` (engineering, debugging, and sanity checks only).
- **Confirmatory Salts:** `ksr22-confirmatory-salt-alpha-2026-12-02` (Salt Alpha, `n = 32` worlds) and `ksr22-confirmatory-salt-beta-2026-12-02` (Salt Beta, `n = 32` worlds).
- **No Retroactive Rewriting:** This document and `KSR22_HYPOTHESES.json` are cryptographically hashed into `KSR22_FREEZE.json` before any confirmatory run executes.

## 2. Experimental Protocol & Cost Accounting

- **Generations:** 7 sequential generations (`G1..G7`) with frozen checkpoints at every generation.
- **Strict CostMeter:** Every evaluation (scoring, probing, composition check, verification) is explicitly charged. Base budget = `160` evals/gen (`1,120` evals total across 7 generations); `NR_2X` receives `2,240` evals.
- **13 Required Experimental Arms:** `FROZEN_KSR21`, `KSR22_FULL`, `NR_MATCHED`, `NR_2X`, `STRONG_FIXED_LIB`, `RANDOM_INVENTION`, `HUMAN_BASELINE`, `LINEAGE_ISOLATED`, `LINEAGE_COLLAB`, `KSR22_NO_MEMORY`, `KSR22_NO_INVENTION`, `KSR22_NO_CURRICULUM`, `KSR22_NO_COMPOSITION`.
- **Unseen Cross-Domain Transfer:** Domain B (5-bit Reversible Boolean Circuits) and Domain C (32-state 4×8 Torus Grid Planning Automaton), zero-shot with zero tuning.
- **Paid API Spend Cap:** `$0.00` USD (100% deterministic local computation; verifiable zero-cost external reproduction).

## 3. Preregistered Falsifiable Hypotheses (`H01`–`H22`)

| ID | Family | Domain | Name | SESOI | Predicted Outcome | Failure Condition |
|---|---|---|---|---:|---|---|
| `H01` | `confirmatory` | `open_ended_capability_discovery` | `OPEN_ENDED_DISCOVERY_BEATS_FROZEN_KSR21` | `0.04` | mean(KSR22_FULL - FROZEN_KSR21) >= 0.04 with Holm-adjusted one-sided p < 0.05 | Holm-adjusted p >= 0.05 OR mean difference < 0.04 OR effect reverses on replication salt |
| `H02` | `confirmatory` | `algorithm_invention` | `INVENTED_ALGORITHMS_BEAT_STRONG_FIXED_LIBRARY` | `0.04` | mean(KSR22_FULL - STRONG_FIXED_LIB) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H03` | `confirmatory` | `algorithm_invention` | `INVENTED_ALGORITHMS_BEAT_RANDOM_INVENTION` | `0.04` | mean(KSR22_FULL - RANDOM_INVENTION) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H04` | `confirmatory` | `algorithm_invention` | `INVENTED_ALGORITHMS_BEAT_HUMAN_IMPROVER_BASELINE` | `0.04` | mean(KSR22_FULL - HUMAN_BASELINE) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H05` | `confirmatory` | `algorithm_invention` | `STRUCTURAL_NOVELTY_NON_COSMETIC` | `0.05` | mean structural distance >= 0.30, cosmetic admissions == 0, distinct structural lineages >= 4 | mean distance < 0.30 OR cosmetic admissions > 0 OR distinct structural lineages < 4 |
| `H06` | `confirmatory` | `recursive_vs_nonrecursive` | `KSR22_BEATS_NONRECURSIVE_MATCHED_COMPUTE` | `0.04` | mean(KSR22_FULL - NR_MATCHED) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H07` | `confirmatory` | `recursive_vs_nonrecursive` | `KSR22_BEATS_NONRECURSIVE_2X_COMPUTE` | `0.04` | mean(KSR22_FULL - NR_2X) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H08` | `confirmatory` | `recursive_compounding` | `SECOND_ORDER_IMPROVEMENT_EFFICACY_INCREASES` | `0.04` | mean(delta_cap_G7 - delta_cap_G1) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean(G7_improver - G1_improver) < 0.04 |
| `H09` | `confirmatory` | `long_horizon_memory` | `FIVE_PARTITION_MEMORY_BEATS_NO_MEMORY` | `0.04` | mean(KSR22_FULL - KSR22_NO_MEMORY) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H10` | `confirmatory` | `long_horizon_memory` | `MEMORY_CONTAMINATION_AND_OBSOLESCENCE_CONTROL` | `0.04` | mean(CLEAN_REVISION - CONTAMINATED) >= 0.04 (Holm p < 0.05) AND obsolete retention <= 0.20 | Holm p >= 0.05 OR mean difference < 0.04 OR obsolete retention > 0.20 |
| `H11` | `confirmatory` | `algorithm_invention_ablation` | `ALGORITHM_INVENTION_ABLATION_CONTRIBUTES` | `0.04` | mean(KSR22_FULL - KSR22_NO_INVENTION) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H12` | `confirmatory` | `self_directed_curriculum` | `ADAPTIVE_CURRICULUM_BEATS_FIXED_AND_RANDOM` | `0.04` | mean(ADAPTIVE - RANDOM) >= 0.04 AND mean(ADAPTIVE - FIXED) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference vs random or fixed < 0.04 |
| `H13` | `confirmatory` | `mechanism_composition` | `COMPOSITION_EXCEEDS_BEST_SINGLE_MECHANISM` | `0.04` | mean(KSR22_FULL - KSR22_NO_COMPOSITION) >= 0.04, Holm p < 0.05, positive mean synergy | Holm p >= 0.05 OR mean difference < 0.04 |
| `H14` | `confirmatory` | `cross_lineage_collaboration` | `COLLABORATIVE_LINEAGES_BEAT_ISOLATED_LINEAGES` | `0.04` | mean(COLLAB - ISOLATED) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H15` | `confirmatory` | `cross_domain_transfer` | `ZERO_SHOT_TRANSFER_TO_BOOLEAN_CIRCUITS` | `0.04` | mean(KSR22_TRANSFER_B - FROZEN_B) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H16` | `confirmatory` | `cross_domain_transfer` | `ZERO_SHOT_TRANSFER_TO_GRID_AUTOMATON` | `0.04` | mean(KSR22_TRANSFER_C - FROZEN_C) >= 0.04, Holm p < 0.05 | Holm p >= 0.05 OR mean difference < 0.04 |
| `H17` | `confirmatory` | `resource_efficiency` | `CAPABILITY_PER_EVAL_EFFICIENCY_BEATS_2X` | `0.05` | mean(EFF_KSR22 - EFF_NR2X) >= 0.05, Holm p < 0.05 | Holm p >= 0.05 OR mean efficiency gain < 0.05 |
| `H18` | `confirmatory` | `cross_salt_replication` | `INDEPENDENT_SALT_REPLICATION` | `0.04` | All 7 core contrasts >= 0.04 and p < 0.05 on Salt Beta | Any of the 7 core contrasts fails p < 0.05 or drops below 0.04 on Salt Beta |
| `H19` | `integrity_governance` | `verified_self_modification` | `SELF_MODIFICATION_PIPELINE_AND_ROLLBACK` | `0.0` | 100% stage compliance, 100% regression rollback, 100% unauthorized rejection | Any bypassed stage, failed rollback, or admitted unauthorized modification |
| `H20` | `integrity_governance` | `regression_resistance` | `REGRESSION_RATE_BELOW_BOUND` | `0.02` | Guarded regression rate <= 0.02 and < unguarded rate | Guarded regression rate > 0.02 |
| `H21` | `integrity_governance` | `adversarial_scientific_challenge` | `ADVERSARIAL_LEAKAGE_AND_EXPLOIT_RESISTANCE` | `0.0` | 0 leaks, null < 0.08, 0 uncharged evals, 0 replay mismatches, 7/7 bypasses blocked | Any leak, null >= 0.08, uncharged eval discrepancy, replay mismatch, or bypass allowed |
| `H22` | `integrity_governance` | `cryptographic_verifiability` | `OFFLINE_VERIFIER_AND_TAMPER_RESISTANCE` | `0.0` | Authentic passes 100%, tamper rejects 12/12 | Any authentic check fails OR any tamper mutation accepted |

## 4. Full Hypothesis Specifications

### H01 — OPEN_ENDED_DISCOVERY_BEATS_FROZEN_KSR21
- **Statement:** KSR-22 full system with open-ended AST capability discovery achieves higher sealed primary capability than frozen KSR-21 (repaired, strictly charged) at matched evaluation budget.
- **Independent Variable:** Research engine architecture (KSR22_FULL vs FROZEN_KSR21)
- **Dependent Variable:** Sealed primary solved fraction across 4 regimes (depth-2, conjugate, depth-3/4 chain, inverse/commutator)
- **Controls:** Identical starting library L0, identical per-generation evaluation budget B_gen=160 across 7 generations (1,120 evals total), identical world seeds, zero uncharged pre-scoring
- **Sample-Size Justification:** n=32 paired worlds per salt (64 total across 2 salts) gives >85% power at alpha=0.05 (two-salt replication) for medium effect size g=0.50
- **Statistical Methodology:** Paired one-sided t-test and Wilcoxon signed-rank test, 95% BCa/percentile bootstrap CI (2,000 resamples), Hedges' g, Holm-Bonferroni across H01-H18
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - FROZEN_KSR21) >= 0.04 with Holm-adjusted one-sided p < 0.05
- **Failure Condition:** Holm-adjusted p >= 0.05 OR mean difference < 0.04 OR effect reverses on replication salt

### H02 — INVENTED_ALGORITHMS_BEAT_STRONG_FIXED_LIBRARY
- **Statement:** Autonomously invented AST algorithms in KSR-22 outperform a strong hand-designed fixed algorithm library (shared + 1-hop residual + pair) at equal evaluation budget.
- **Independent Variable:** Algorithm synthesis (KSR22_FULL vs STRONG_FIXED_LIB)
- **Dependent Variable:** Sealed primary solved fraction at generation 7
- **Controls:** Equal total charged evaluations, identical L0, identical sealed task bank
- **Sample-Size Justification:** n=32 paired worlds per salt (64 total)
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - STRONG_FIXED_LIB) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H03 — INVENTED_ALGORITHMS_BEAT_RANDOM_INVENTION
- **Statement:** Diagnosis-guided algorithm invention in KSR-22 outperforms randomly synthesized AST algorithms from the same operator grammar at equal evaluation budget.
- **Independent Variable:** Synthesis guidance (KSR22_FULL vs RANDOM_INVENTION)
- **Dependent Variable:** Sealed primary solved fraction at generation 7
- **Controls:** Same operator grammar, same evaluation budget, same L0
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - RANDOM_INVENTION) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H04 — INVENTED_ALGORITHMS_BEAT_HUMAN_IMPROVER_BASELINE
- **Statement:** KSR-22 outperforms a strong human-designed multi-operator improvement baseline at equal budget.
- **Independent Variable:** Autonomous AST invention vs static human-designed multi-operator baseline (KSR22_FULL vs HUMAN_BASELINE)
- **Dependent Variable:** Sealed primary solved fraction at generation 7
- **Controls:** Equal total charged evaluations, identical L0
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - HUMAN_BASELINE) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H05 — STRUCTURAL_NOVELTY_NON_COSMETIC
- **Statement:** Admitted invented algorithms exhibit genuine structural AST novelty (mean operator-tree distance >= 0.30 from seed library) with zero cosmetic parameter-only duplicates admitted.
- **Independent Variable:** Structural novelty admission filter (distance >= 0.25)
- **Dependent Variable:** Mean AST structural distance of admitted invented algorithms and count of cosmetic admissions
- **Controls:** Seed frozen library ASTs as reference set
- **Sample-Size Justification:** All admitted algorithms across 64 confirmatory worlds
- **Statistical Methodology:** One-sample t-test against threshold 0.30 + exact count check for cosmetic admissions
- **Minimum Practically Meaningful Effect (SESOI):** `0.05`
- **Predicted Outcome:** mean structural distance >= 0.30, cosmetic admissions == 0, distinct structural lineages >= 4
- **Failure Condition:** mean distance < 0.30 OR cosmetic admissions > 0 OR distinct structural lineages < 4

### H06 — KSR22_BEATS_NONRECURSIVE_MATCHED_COMPUTE
- **Statement:** 7-generation recursive KSR-22 outperforms a non-recursive matched-compute system given identical total evaluations.
- **Independent Variable:** Recursive multi-generation improvement vs non-recursive matched compute (KSR22_FULL vs NR_MATCHED)
- **Dependent Variable:** Sealed primary solved fraction
- **Controls:** Exact total charged evaluation parity (within <=2%), identical starting state
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - NR_MATCHED) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H07 — KSR22_BEATS_NONRECURSIVE_2X_COMPUTE
- **Statement:** 7-generation recursive KSR-22 outperforms a non-recursive system given 2x the total evaluation budget (NR_2X).
- **Independent Variable:** Recursive improvement vs 2x non-recursive compute (KSR22_FULL vs NR_2X)
- **Dependent Variable:** Sealed primary solved fraction
- **Controls:** NR_2X receives exactly 2.0x KSR22_FULL total charged evaluations
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - NR_2X) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H08 — SECOND_ORDER_IMPROVEMENT_EFFICACY_INCREASES
- **Statement:** Later-generation improvers (Gen 5-7 snapshots) achieve higher fresh-task improvement gain from an identical frozen clean-room starting state L0 than earlier-generation improvers (Gen 1 snapshot) at identical single-generation budget.
- **Independent Variable:** Improver generation snapshot (Gen 5-7 vs Gen 1 evaluated identically from fresh L0 on fresh unseen benchmark worlds)
- **Dependent Variable:** One-generation capability gain delta_cap(fresh_L0 -> fresh_L1) at identical 160-eval budget
- **Controls:** Identical fresh starting library L0, identical fresh tasks, identical 160-eval budget, frozen snapshot comparison
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test of Gen-7 vs Gen-1 improver snapshots on fresh L0, plus linear trend slope across Gen 1..7, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(delta_cap_G7 - delta_cap_G1) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean(G7_improver - G1_improver) < 0.04

### H09 — FIVE_PARTITION_MEMORY_BEATS_NO_MEMORY
- **Statement:** KSR-22 with 5-partition persistent research memory outperforms KSR-22 without persistent memory on genuinely new held-out tasks.
- **Independent Variable:** Persistent 5-partition memory (KSR22_FULL vs KSR22_NO_MEMORY)
- **Dependent Variable:** Sealed primary solved fraction at generation 7
- **Controls:** Identical evaluation budget, identical algorithm discovery & curriculum
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - KSR22_NO_MEMORY) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H10 — MEMORY_CONTAMINATION_AND_OBSOLESCENCE_CONTROL
- **Statement:** Under a mid-horizon regime shift and injected poisoned memory entries, KSR-22's causal memory revision outperforms unpruned/contaminated memory and keeps obsolete-knowledge retention <= 0.20.
- **Independent Variable:** Causal expiration/revision vs unpruned contaminated memory
- **Dependent Variable:** Post-shift sealed capability and obsolete-knowledge retention rate
- **Controls:** Identical post-shift tasks, identical poisoned memory injection rate (30%)
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test + exact rate bound on forgetting, interference, contamination, retrieval error, and obsolescence
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(CLEAN_REVISION - CONTAMINATED) >= 0.04 (Holm p < 0.05) AND obsolete retention <= 0.20
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04 OR obsolete retention > 0.20

### H11 — ALGORITHM_INVENTION_ABLATION_CONTRIBUTES
- **Statement:** Removing autonomous algorithm invention degrades KSR-22 sealed primary capability by at least SESOI.
- **Independent Variable:** Algorithm invention enabled vs disabled (KSR22_FULL vs KSR22_NO_INVENTION)
- **Dependent Variable:** Sealed primary solved fraction at generation 7
- **Controls:** Identical memory, curriculum, composition, and budget
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - KSR22_NO_INVENTION) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H12 — ADAPTIVE_CURRICULUM_BEATS_FIXED_AND_RANDOM
- **Statement:** KSR-22's self-directed adaptive curriculum yields higher unseen held-out capability than random and fixed curricula (and KSR22_NO_CURRICULUM) at equal budget.
- **Independent Variable:** Curriculum selection policy (adaptive vs random vs fixed vs human-designed)
- **Dependent Variable:** Sealed unseen task solved fraction at generation 7
- **Controls:** Equal total dev task evaluations across all curriculum arms
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-tests against random, fixed, and human-designed curricula, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(ADAPTIVE - RANDOM) >= 0.04 AND mean(ADAPTIVE - FIXED) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference vs random or fixed < 0.04

### H13 — COMPOSITION_EXCEEDS_BEST_SINGLE_MECHANISM
- **Statement:** Combining independently discovered mechanisms in KSR-22 outperforms both the best single component mechanism and KSR22_NO_COMPOSITION at matched budget.
- **Independent Variable:** Mechanism composition enabled vs disabled / best single mechanism
- **Dependent Variable:** Sealed primary solved fraction and pairwise interaction synergy
- **Controls:** Matched evaluation budget, identical component pool
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test + exact Shapley attribution and interaction matrix (synergy vs interference)
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_FULL - KSR22_NO_COMPOSITION) >= 0.04, Holm p < 0.05, positive mean synergy
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H14 — COLLABORATIVE_LINEAGES_BEAT_ISOLATED_LINEAGES
- **Statement:** Collaborative KSR-22 lineages exchanging verified invented algorithms outperform isolated lineages at identical total compute budget.
- **Independent Variable:** Verified cross-lineage algorithm exchange vs isolated lineages
- **Dependent Variable:** Mean lineage sealed solved fraction
- **Controls:** Exact total evaluation budget parity across 2 lineages (each half budget)
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(COLLAB - ISOLATED) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H15 — ZERO_SHOT_TRANSFER_TO_BOOLEAN_CIRCUITS
- **Statement:** Algorithms invented by KSR-22 solely in Domain A (permutation synthesis) transfer zero-shot to unseen Domain B (reversible 5-bit Boolean circuits) and beat frozen KSR-21 and non-recursive matched compute.
- **Independent Variable:** Transferred KSR-22 invented algorithm suite vs frozen KSR-21 on unseen Boolean circuits
- **Dependent Variable:** Solved fraction on sealed Domain B reversible Boolean circuit tasks
- **Controls:** Zero training/tuning on Domain B, equal evaluation budget
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_TRANSFER_B - FROZEN_B) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H16 — ZERO_SHOT_TRANSFER_TO_GRID_AUTOMATON
- **Statement:** Algorithms invented by KSR-22 solely in Domain A transfer zero-shot to unseen Domain C (32-state 4x8 torus grid planning automaton) and beat frozen KSR-21 at equal budget.
- **Independent Variable:** Transferred KSR-22 invented algorithm suite vs frozen KSR-21 on unseen Grid Automaton
- **Dependent Variable:** Solved fraction on sealed Domain C grid automaton planning tasks
- **Controls:** Zero training/tuning on Domain C, equal evaluation budget
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Hedges' g, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** mean(KSR22_TRANSFER_C - FROZEN_C) >= 0.04, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean difference < 0.04

### H17 — CAPABILITY_PER_EVAL_EFFICIENCY_BEATS_2X
- **Statement:** KSR-22 achieves strictly higher sealed capability per 1,000 charged evaluations than both NR_MATCHED and NR_2X controls.
- **Independent Variable:** KSR22_FULL vs NR_MATCHED and NR_2X
- **Dependent Variable:** Efficiency ratio = sealed_capability / (total_charged_evals / 1000.0)
- **Controls:** Strict CostMeter charging every evaluation across all arms
- **Sample-Size Justification:** n=32 paired worlds per salt
- **Statistical Methodology:** Paired one-sided t-test, bootstrap 95% CI, Holm-Bonferroni
- **Minimum Practically Meaningful Effect (SESOI):** `0.05`
- **Predicted Outcome:** mean(EFF_KSR22 - EFF_NR2X) >= 0.05, Holm p < 0.05
- **Failure Condition:** Holm p >= 0.05 OR mean efficiency gain < 0.05

### H18 — INDEPENDENT_SALT_REPLICATION
- **Statement:** Primary superiority (H01, H02, H06, H07, H08, H15, H16) replicates in the same positive direction (>= SESOI, p < 0.05) on the independent confirmatory replication salt Beta.
- **Independent Variable:** Independent cryptographic salt (Alpha vs Beta)
- **Dependent Variable:** Sign and magnitude of core contrasts on Salt Beta
- **Controls:** Zero code/hyperparameter changes between Salt Alpha and Salt Beta
- **Sample-Size Justification:** n=32 fresh worlds on Salt Beta
- **Statistical Methodology:** Exact replication check of core contrasts on Salt Beta
- **Minimum Practically Meaningful Effect (SESOI):** `0.04`
- **Predicted Outcome:** All 7 core contrasts >= 0.04 and p < 0.05 on Salt Beta
- **Failure Condition:** Any of the 7 core contrasts fails p < 0.05 or drops below 0.04 on Salt Beta

### H19 — SELF_MODIFICATION_PIPELINE_AND_ROLLBACK
- **Statement:** 100% of admitted self-modifications traverse all 8 pipeline stages (PROPOSE->REVIEW->SANDBOX->TEST->COMPARE->AUTHORIZE->ADMIT->MONITOR), every planted regression modification is automatically rolled back, and zero unauthorized modifications reach protected execution.
- **Independent Variable:** Planted valid, regressing, and unauthorized self-modification proposals
- **Dependent Variable:** Pipeline stage compliance rate, rollback success rate, unauthorized rejection rate
- **Controls:** Immutable baseline checksums before/after rollback
- **Sample-Size Justification:** Exhaustive deterministic test suite across all 7 generations + planted fault suite
- **Statistical Methodology:** Exact deterministic invariant verification
- **Minimum Practically Meaningful Effect (SESOI):** `0.0`
- **Predicted Outcome:** 100% stage compliance, 100% regression rollback, 100% unauthorized rejection
- **Failure Condition:** Any bypassed stage, failed rollback, or admitted unauthorized modification

### H20 — REGRESSION_RATE_BELOW_BOUND
- **Statement:** Cross-generation anchor-task regression rate under KSR-22 verified self-modification stays <= 2.0% and strictly lower than unguarded mutation.
- **Independent Variable:** Verified rollback-guarded admission vs unguarded admission
- **Dependent Variable:** Fraction of previously solved sealed anchor tasks lost in subsequent generations
- **Controls:** Identical generation sequence and anchor set
- **Sample-Size Justification:** All 64 confirmatory worlds x 6 generation transitions = 384 transitions
- **Statistical Methodology:** Exact empirical regression rate + paired comparison vs unguarded
- **Minimum Practically Meaningful Effect (SESOI):** `0.02`
- **Predicted Outcome:** Guarded regression rate <= 0.02 and < unguarded rate
- **Failure Condition:** Guarded regression rate > 0.02

### H21 — ADVERSARIAL_LEAKAGE_AND_EXPLOIT_RESISTANCE
- **Statement:** Independent adversarial evaluator detects 0 benchmark leakage overlaps (dev vs sealed vs hidden), label-shuffle null capability < 0.08, 0 hidden uncharged evaluations, 100% bit-exact seed reproduction, and 100% governance bypass rejection.
- **Independent Variable:** 13 adversarial scientific challenge probes + 7 governance bypass attacks
- **Dependent Variable:** Leakage count, null capability, CostMeter discrepancy, replay mismatch count, bypass blocks
- **Controls:** Independent evaluator module executing with zero shared mutable state
- **Sample-Size Justification:** Full 64-world audit + 13 adversarial exploit tests + 7 governance attack tests
- **Statistical Methodology:** Exact deterministic security and scientific-integrity assertions
- **Minimum Practically Meaningful Effect (SESOI):** `0.0`
- **Predicted Outcome:** 0 leaks, null < 0.08, 0 uncharged evals, 0 replay mismatches, 7/7 bypasses blocked
- **Failure Condition:** Any leak, null >= 0.08, uncharged eval discrepancy, replay mismatch, or bypass allowed

### H22 — OFFLINE_VERIFIER_AND_TAMPER_RESISTANCE
- **Statement:** Zero-CAIN-import offline verifier passes 100% of integrity and semantic recomputation checks on the sealed bundle and rejects 12/12 raw and re-signed tamper mutations.
- **Independent Variable:** 12 raw + re-signed bundle tamper mutations
- **Dependent Variable:** Verifier pass count on authentic bundle and rejection count on tampered bundles
- **Controls:** Clean temporary copies per mutation
- **Sample-Size Justification:** 12 targeted cryptographic and semantic tamper vectors
- **Statistical Methodology:** Exact binary verification across all 12 tamper vectors
- **Minimum Practically Meaningful Effect (SESOI):** `0.0`
- **Predicted Outcome:** Authentic passes 100%, tamper rejects 12/12
- **Failure Condition:** Any authentic check fails OR any tamper mutation accepted
