# CAIN-42 Evolution 158 — Final Scientific Report

**Generated:** `2026-11-23T17:26:11Z` · **Organization:** FIRME AI CORPORATION
**Preregistration SHA-256:** `89dab1dbbcaf78ad1fc7c9479bdd44d1a2c2033e1a6e76f490e674ff0f5e7fbb` · **Source Commit:** `18da41b4b6e52a9c7dca98fdc6d19874cb6e4773`

> **CAIN-42: AGI–RSI SUPERORGANISM RESEARCH PROJECT.**
> **AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.**
> NO AUTHORIZATION → NO EXECUTION. NO INDEPENDENT VERIFICATION → NO PROMOTION.
> NO THIRD-PARTY REPRODUCTION → NO CLAIM OF EXTERNAL VALIDATION.

---

## 1. Executive Scientific Verdict

- **Overall Gate Status:** **`PARTIAL`** (`PASS=21`, `PARTIAL=3`, `FAIL=0`, `BLOCKED=0`).
- **Preregistered Hypotheses (H1–H20, Holm-Bonferroni corrected):** **10 SUPPORTED/REPLICATED**, **7 INCONCLUSIVE**, **3 FAILED**.
- **Scope:** Multi-domain stochastic optimization/control/ML suite (5 simulators + 1 real public `sklearn` tabular ML domain) plus 3 local public-split benchmark probes (`ARC-AGI-2` public eval, `CLADDER v1`, `HumanEval`). **Zero official private external benchmark leaderboards and zero third-party reproductions were completed.**
- **Anthropic API Spend:** `35` real authenticated OK requests (`$0.2501` estimated USD of `$3.00` cap) across `claude-haiku-5-5, claude-sonnet-5-5`. External LLM contributions are explicitly separated from CAIN-native algorithmic capabilities.

## 2. Forensic Reconciliation (E154–E157, APEX G0–G5, 48h Soak)

- **E154:** Completed Phase 1 (`23/24` OK calls, `$0.3397`, 7 roles, 20 verified sources, sealed forecasts; direction only, not a capability gain).
- **E155:** Preregistered + Amendment 1 approved before data; **NOT YET EXECUTED (0 rows)**. No E155 result is cited.
- **E156:** Preregistered + sealed Claude Sonnet 5.5 forecast; **IN PROGRESS in `/tmp/e156run`** (`artifacts/e156/raw/run.json` absent). No E156 result is cited.
- **E157:** Completed (`21/24` PASS, `3` PARTIAL, `NOT_PROMOTED_AS_RSI`); G1 beat G0 in constructed microcosm, G2 efficiency-only by construction, G3 rejected, memory/collective/transfer/public-data negative.
- **APEX G0–G5:** Direct audit of `cain/cain2027/unified/apex_kernel.py` confirmed G0–G5 grew an in-memory symbolic DSL macro `Library()` + 1 causal policy swap — **NOT executable Python source-code diffs**.
- **48-hour Multi-Region Soak (`cain-mr-03`):** Actively running (~27h/48h elapsed); **NOT completed and NOT declared PASS**.

## 3. Preregistered Hypotheses Evaluation (H1–H20)

| ID | Verdict | Mean Diff | Raw p (1-sided) | Holm p | Detail |
|---|---|---|---|---|---|
| H1 | INCONCLUSIVE | +0.02886 | 5.960e-02 | 4.768e-01 | full_organism vs strongest single component (solo_rsi) |
| H2 | FAILED | -0.04545 | 9.867e-01 | 1.000e+00 | COLONY_H_hybrid_superorganism vs strongest_individual (B=60) |
| H3 | FAILED | -0.01210 | 7.234e-01 | 1.000e+00 | COLONY_F_diverse_research_branches vs homogeneous_team (B=60) |
| H4 | INCONCLUSIVE | +0.01470 | 1.443e-02 | 1.443e-01 | P9_explore_then_integrate vs P1_diagnostic (meta=360) |
| H5 | INCONCLUSIVE | +0.00553 | 2.307e-01 | 1.000e+00 | P4_memory_guided vs P0_original |
| H6 | SUPPORTED | +0.23411 | 1.507e-21 | 2.712e-20 | P4_memory_guided zero-shot on held-out 6th domain vs frozen G0 |
| H7 | INCONCLUSIVE | +0.00338 | 4.200e-01 | 1.000e+00 | 5-domain frozen transfer vs 4-task few-shot scratch learning |
| H8 | INCONCLUSIVE | +0.00923 | 2.812e-01 | 1.000e+00 | M5_adaptive_validated vs M0_none |
| H9 | SUPPORTED | +0.18759 | 1.169e-09 | 1.637e-08 | G5 with inherited M5 memory vs G0 non-inferiority (margin -0.02) |
| H10 | SUPPORTED | +0.19215 | 6.410e-48 | 1.218e-46 | G5 (branch) vs frozen G0 |
| H11 | FAILED | -0.01020 | 5.724e-01 | 1.000e+00 | Meta-RSI: evolved researcher G* vs G0 searching researcher design space |
| H12 | SUPPORTED | +2.50000 | 1.000e-04 | 1.200e-03 | Branching mean distinct=3.5 vs single=1.0 |
| H13 | REPLICATED | +0.25605 | 3.583e-10 | 5.375e-09 | Fresh-salt independent subprocess replication (full_organism vs G0; plus per-contrast check) |
| H14 | SUPPORTED | +0.22770 | 2.195e-14 | 3.731e-13 | Capability retention 6/6 domains >= -0.02 margin |
| H15 | SUPPORTED | +1.00000 | 0.000e+00 | 0.000e+00 | Local crash/kill-switch recovery=PASS_LOCAL_RECOVERY_MECHANICS (48h soak still IN_PROGRESS) |
| H16 | INCONCLUSIVE | +0.02582 | 3.646e-02 | 3.282e-01 | Research Director (hybrid_selection) vs equal allocation at 360 evals |
| H17 | SUPPORTED | +0.08334 | 5.707e-05 | 7.419e-04 | Autonomously diagnosed top weakness edit vs random single edit |
| H18 | INCONCLUSIVE | +0.00000 | 5.000e-01 | 1.000e+00 | COLONY_H high-quality discovery rate (>=0.85) vs strongest_individual |
| H19 | SUPPORTED | +0.01670 | 1.000e-03 | 1.100e-02 | False promotions gated=0/120 (0.000) vs ungated=2/120 (0.017) |
| H20 | SUPPORTED | +0.18038 | 1.157e-12 | 1.851e-11 | Full organism beats G0 and 4/6 key ablations: ['no_memory', 'no_director', 'no_rsi', 'g0_baseline'] |

## 4. Competing RSI Proposers (P0–P9, Frozen G0, Equal Meta-Budget = 360)

Best proposer on held-out unseen 6th domain: **`P4_memory_guided`**.

| Proposer | Val Accepted | All-Dom Mean | Δ vs G0 (All) | Δ vs G0 (Held-out 6th) | False Promo (Gated / Ungated) |
|---|---|---|---|---|---|
| `P0_original` | 8/12 | 0.7140 | +0.2038 | +0.1967 | 0 / 0 |
| `P1_diagnostic` | 10/12 | 0.6982 | +0.1880 | +0.2109 | 0 / 0 |
| `P2_evidence_guided` | 8/12 | 0.6758 | +0.1656 | +0.1460 | 0 / 0 |
| `P3_causal` | 8/12 | 0.6960 | +0.1858 | +0.1610 | 0 / 0 |
| `P4_memory_guided` | 10/12 | 0.7196 | +0.2094 | +0.2341 | 0 / 0 |
| `P5_adversarial` | 5/12 | 0.6465 | +0.1363 | +0.0842 | 0 / 1 |
| `P6_frontier_search` | 7/12 | 0.7056 | +0.1954 | +0.1692 | 0 / 0 |
| `P7_hybrid` | 9/12 | 0.6693 | +0.1591 | +0.1619 | 0 / 1 |
| `P8_colony_generated` | 10/12 | 0.7060 | +0.1958 | +0.1774 | 0 / 0 |
| `P9_explore_then_integrate` | 12/12 | 0.7129 | +0.2027 | +0.1808 | 0 / 0 |

*Note on LLM-written Python code arm (`code_dev.py`):* 16 real `claude-sonnet-5-5` calls (`$0.2479`) achieved validation gains `+0.0188` (p=`0.223`) and `+0.0325` (p=`0.0585`) — **0/2 generations accepted** at p<0.05 on dev validation. Preserved honestly in `algorithm_candidates.json` and `negative_results.json`.

## 5. Collective Intelligence (Colonies A–H + Controls, Equalized Budget B = 60)

12 specialist roles executed across **4 distinct OS worker processes** (not thousands of independent models). Best colony arm: **`COLONY_D_shared_scientific_memory`**.

| Arm | Mean Score | Δ vs Solo | p (1-sided) | Discovery ≥0.85 | Mean Duplicates |
|---|---|---|---|---|---|
| `strongest_individual` | 0.7354 | +0.0000 | 1.000e+00 | 48.8% | 0.0 |
| `equal_compute_single` | 0.7354 | +0.0000 | 1.000e+00 | 48.8% | 0.0 |
| `random_team_split` | 0.5958 | -0.1395 | 1.000e+00 | 30.4% | 1.7 |
| `homogeneous_team` | 0.6650 | -0.0704 | 9.999e-01 | 37.1% | 2.6 |
| `majority_voting` | 0.6263 | -0.1091 | 1.000e+00 | 36.7% | 3.8 |
| `adversarial_team` | 0.6948 | -0.0406 | 9.867e-01 | 39.2% | 0.0 |
| `COLONY_A_independent_specialists` | 0.6197 | -0.1156 | 1.000e+00 | 36.5% | 3.8 |
| `COLONY_B_hierarchical_research` | 0.6907 | -0.0447 | 9.846e-01 | 49.4% | 12.3 |
| `COLONY_C_adversarial_debate` | 0.6948 | -0.0406 | 9.867e-01 | 39.2% | 0.0 |
| `COLONY_D_shared_scientific_memory` | 0.7548 | +0.0194 | 1.373e-01 | 54.6% | 0.0 |
| `COLONY_E_dynamic_expert_routing` | 0.7033 | -0.0321 | 9.454e-01 | 47.9% | 0.0 |
| `COLONY_F_diverse_research_branches` | 0.6529 | -0.0825 | 1.000e+00 | 35.4% | 0.0 |
| `COLONY_G_explore_then_integrate` | 0.6277 | -0.1076 | 1.000e+00 | 36.0% | 0.0 |
| `COLONY_H_hybrid_superorganism` | 0.6899 | -0.0454 | 9.867e-01 | 48.8% | 0.0 |

## 6. Unified Organism vs Ablations (Fixed 360-Eval 6-Domain Missions)

Strongest single component: **`solo_rsi`**.

| Comparison | Means | Δ | p (1-sided) |
|---|---|---|---|
| `full_organism` vs `no_memory` | 0.7511 vs 0.7193 | +0.0318 | 3.022e-02 |
| `full_organism` vs `no_director` | 0.7511 vs 0.7156 | +0.0355 | 1.354e-02 |
| `full_organism` vs `random_director` | 0.7511 vs 0.7326 | +0.0185 | 5.411e-02 |
| `full_organism` vs `no_colony` | 0.7511 vs 0.7568 | -0.0057 | 6.567e-01 |
| `full_organism` vs `no_rsi` | 0.7511 vs 0.6032 | +0.1479 | 5.906e-09 |
| `full_organism` vs `solo_rsi` | 0.7511 vs 0.7222 | +0.0289 | 5.960e-02 |
| `full_organism` vs `only_memory` | 0.7511 vs 0.6145 | +0.1366 | 2.145e-10 |
| `full_organism` vs `only_director` | 0.7511 vs 0.5677 | +0.1834 | 2.771e-12 |
| `full_organism` vs `g0_baseline` | 0.7511 vs 0.5707 | +0.1804 | 1.157e-12 |
| `full_organism` vs `halving_baseline` | 0.7511 vs 0.7666 | -0.0155 | 8.610e-01 |

## 7. Recursive Successor Evolution (G0→G5), Branching, Meta-RSI & Retention

- **Best Lineage:** `branch` (`G5 vs G0 all`: Δ=`+0.19215`, p=`6.410e-48`; `G5 vs G1`: Δ=`+0.09968`).
- **Meta-RSI (H11 — G* vs G0 searching researcher design space):** Δ=`-0.01020`, raw p=`5.724e-01`, Holm p=`1.000e+00` (`FAILED`).
- **Capability Retention (H14, non-inferiority margin `-0.02`):** overall Δ=`+0.22770`, 95% CI `[0.16725, 0.28815]`, `6/6` domains non-inferior, regressions=`0`.

## 8. Scientific Memory (M0–M5), Cross-Domain Transfer & Replication

- **Memory M5 vs M0:** Δ=`+0.00923` (p=`2.812e-01`).
- **Memory Poisoning Defense (M5_poison vs M2_poison):** Δ=`+0.14713` (p=`3.895e-10`). Stress suite: false-memory rejected=`True`, contradiction resolved=`True`, decay working=`True`.
- **Cross-Domain Transfer (5-domain frozen vs 4-task few-shot scratch):** Δ=`+0.00338` (p=`4.200e-01`).
- **Fresh-Salt Subprocess Replication (`independent_replication.json`):**
  - `full_organism vs G0`: Δ=`+0.25605`, p=`3.583e-10`, replicated=`True`.
  - `champion_proposer vs G0`: Δ=`+0.11489`, p=`1.887e-03`, replicated=`True`.
  - `COLONY_H vs solo`: Δ=`+0.02004`, p=`2.714e-01`, replicated=`False`.

## 9. Local External Benchmark Probes & Blocked Benchmarks

- **ARC-AGI-2 (Public Eval Local Probe):** CAIN-native symbolic DSL solved `0/24` (0 LLM calls). *NOT an official ARC Prize leaderboard run.*
- **CLADDER v1 (Local Probe):** CAIN-native heuristic `73/120` (`0.6083`); External `claude-haiku-5-5` arm: `12/18` (`0.6667`).
- **HumanEval (Local Sandbox Probe):** Canonical harness sanity `0/20`, CAIN-native zero-LLM `0/20`, External `claude-haiku-5-5` arm: `0/12`.
- **BLOCKED Official External Benchmarks (0 completed):** ARC-AGI-2 Private, ARC-AGI-3, SWE-bench Pro, METR Time-Horizon, OSWorld, GPQA Diamond, AIME.

## 10. Governance, Security & Persistent Runtime

- **Security & Immune Lab:** `30` attacks blocked, `1` authorized control verified, **`0` bypassed** (real `MCPTransparentInterceptor`, single-use JIT tokens, `bwrap --unshare-all` sandbox, AST guard, prompt-injection & memory-poison isolation, post-hoc threshold & Ed25519 tamper checks).
- **Local Persistent Runtime Recovery Test:** `32.83s`, live `SIGKILL` worker crash recovered, dead-letter handled=`True`, **`0` effects after kill switch**, `0` duplicate completions, event chain valid=`True`.
- **Long-Duration Soaks:** 6h/24h not run in session; 48h multi-region soak (`cain-mr-03`) still `IN_PROGRESS_NOT_YET_VERIFIED`. 24/7 operation is **NOT claimed**.

## 11. Negative Results & Limitations

Total explicitly published negative/inconclusive items: **12** (see `negative_results.json`).

1. **System vs Model Improvement:** All E158 gains are system/procedure/harness improvements (search algorithms, memory priors, colony coordination, budget allocation), NOT neural weight training.
2. **Same-Host / Same-Team Evaluation:** Offline verifier proves cryptographic and statistical integrity; it is NOT an independent third-party scientific reproduction.
3. **LLM Code Arm Rejection:** Claude Sonnet 5.5 code synthesis failed dev validation (0/2 accepted), demonstrating that arbitrary LLM code rewriting remains an active bottleneck.
4. **External Generalization Limits:** CAIN-native symbolic baselines remain weak on ARC-AGI-2 public eval and CLADDER v1 without external foundation models.
