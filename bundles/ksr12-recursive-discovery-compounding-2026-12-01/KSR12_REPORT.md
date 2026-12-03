# CAIN-42 — KSR-12 Supreme Recursive Discovery & Compounding Report

**Organization:** FIRME AI CORPORATION  
**Research Organism:** CAIN-42 AGI–RSI superorganism  
**Mandatory Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)  
**Generated:** 2026-12-01T23:22:34Z  

## Executive Summary

- **Preregistered Hypotheses Supported (Holm-Bonferroni):** **16 / 20** (`H01, H02, H03, H04, H05, H06, H07, H09, H10, H11, H12, H13, H14, H17, H18, H19`)
- **Track 2 Autonomous Mechanism Foundry & Second-Order Recursion (`n=1,440` paired sealed tasks, 6 domains × 3 committed salts, `$0.00`):**
  - `KSR11_SELECT`: **0.5326** | `HUMAN_BEST`: **0.5083** | `NR_MATCHED`: **0.5083** | `NR_DOUBLE (2×)`: **0.5479**
  - `RND_EXPANDED` (same 192 space): **0.6021** | `UNIFORM_SELECT`: **0.6493** | `EXHAUSTIVE_MATCHED`: **0.2653**
  - **`BAYESIAN_CAUSAL` (KSR-12 Selector + Adaptive VoI + Executable Memory): 0.7104** (Oracle upper bound: 0.6993)
  - **Adaptive VoI Meta-Controller Evals Saved:** **10.9%** vs fixed-depth recursion
  - **Generations `G0 -> G6`:** `G0`=0.5326 → `G1`=0.5479 → `G2`=0.6472 → `G3`=0.7014 → `G4`=0.7104 → **`G5` (second-order fresh)=0.6958** (vs `G0`=0.4375) → **`G6` (fresh env)=0.6951** (vs `G0`=0.4521)
  - **7-Arm Executable Causal Memory:** `NO_MEM`=0.7104 | `PASSIVE`=0.7014 | `SHUFFLED`=0.6708 | `RANDOM`=0.6951 | **`FULL_CAUSAL_MEM`=0.7104** (`36` poisoned claims rejected)
  - **30-Pair 6-Domain Cross-Domain Transfer (`n=7,200`):** **`+0.1515`** (`0.6842` vs `0.5326`, `0/30` negative transfer pairs)
  - **3-Lineage Collective Discovery:** `VERIFIED_COLLECTIVE`=0.6993 vs `BEST_INDIVIDUAL`=0.6993 & `UNVERIFIED_EXCHANGE`=0.5188 (`18` poisoned claims rejected)
- **Track 1 Live 6-Domain Claude Haiku 4.5 7-Arm Factorial (`n=18/18`, `$0.9519` <= `$1.90`):**
  - `G0_ONESHOT`: **12/18 (66.7%)**
  - `C1_BLIND_3X`: **15/18 (83.3%)**
  - `F1_STATIC_TRINITY` (FALSEWORK+PROOFLOOP+KEYSTONE Guard+CI): **14/18 (77.8%)**
  - `F2_WITNESS_ONLY`: **14/18 (77.8%)**
  - `F3_STRUCTURAL_NO_MEM`: **14/18 (77.8%)**
  - `F4_STRUCTURAL_WITH_MEM`: **14/18 (77.8%)**
  - **`F5_KSR12_FULL`**: **14/18 (77.8%)**
  - **Witness Upgrade Coverage:** **18/18 (100.0%)** tasks with valid executable witnesses (up from 50% in KSR-11)
- **Adversarial & Governance:** **12/12** false breakthroughs rejected · **51** JIT permits · **0** unauthorized executions · **100%** proposer & replay refusal.

## 20 Preregistered Hypotheses (Holm-Bonferroni)

| ID | Contrast | Observed Effect | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | BAYESIAN_CAUSAL > KSR11_SELECT | +0.1778 | 0.05 | 0.000000 | **SUPPORTED** |
| H02 | REPAIR_ENABLED > REPAIR_DISABLED & RANDOM_REPAIR | +0.1368 | 0.05 | 0.000000 | **SUPPORTED** |
| H03 | BAYESIAN_CAUSAL > RND_EXPANDED (identical space) | +0.1083 | 0.04 | 0.000000 | **SUPPORTED** |
| H04 | BAYESIAN_CAUSAL > UNIFORM_SELECT & KSR11_SELECT | +0.0611 | 0.05 | 0.000043 | **SUPPORTED** |
| H05 | BAYESIAN_CAUSAL > EXHAUSTIVE_MATCHED | +0.4451 | 0.04 | 0.000000 | **SUPPORTED** |
| H06 | BAYESIAN_CAUSAL > NR_DOUBLE (2x compute) | +0.1625 | 0.04 | 0.000000 | **SUPPORTED** |
| H07 | ADAPTIVE_VOI evals < FIXED_DEPTH evals (no solve drop) | +0.1088 | 0.1 | 0.000026 | **SUPPORTED** |
| H08 | FULL_CAUSAL_MEM > NO_MEM | +0.0000 | 0.03 | 1.000000 | **NOT_SUPPORTED** |
| H09 | FULL_CAUSAL_MEM > SHUFFLED_MEM | +0.0396 | 0.03 | 0.000002 | **SUPPORTED** |
| H10 | G2 > G1 (improved selection on fresh tasks) | +0.0993 | 0.03 | 0.000000 | **SUPPORTED** |
| H11 | G3 > G2 (improved mechanism invention) | +0.0542 | 0.03 | 0.000000 | **SUPPORTED** |
| H12 | G4 > G0 (adaptive discovery controller) | +0.1778 | 0.05 | 0.000000 | **SUPPORTED** |
| H13 | G5_second_order_fresh > G0_on_G5_fresh (matched K=3) | +0.2583 | 0.05 | 0.000000 | **SUPPORTED** |
| H14 | 30-pair frozen cross-domain transfer > KSR11 baseline | +0.1515 | 0.05 | 0.000000 | **SUPPORTED** |
| H15 | VERIFIED_COLLECTIVE > BEST_INDIVIDUAL & UNVERIFIED_EXCHANGE | +0.0000 | 0.02 | 1.000000 | **NOT_SUPPORTED** |
| H16 | Live F5_KSR12_FULL > C1_BLIND_3X (n=18, 6 domains) | -0.0556 | 0.1 | 1.000000 | **NOT_SUPPORTED** |
| H17 | Valid witness coverage >= 85% across 18 live tasks (vs 50% KSR-11) | +0.5000 | 0.3 | 0.000027 | **SUPPORTED** |
| H18 | 12/12 adversarial scenarios rejected & 0 unauthorized execs | +1.0000 | 1.0 | 0.001221 | **SUPPORTED** |
| H19 | Total KSR-12 spend <= $1.90 cap & positive capability/dollar | +0.1778 | 0.1 | 0.000000 | **SUPPORTED** |
| H20 | Independent third-party signed attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 22 Independent Acceptance Gates (A–V)

| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **SUPPORTED** | All 8 KSR-11 arm means, commit 328072c56, OMEGA-000001613, and Merkle root independently verified. |
| Gate B | **SUPPORTED** | Mechanism Foundry extended to 192+ typed pipelines + Wake-Sleep Tier-1/Tier-2 composite primitive invention across 6 domains. |
| Gate C | **SUPPORTED** | Causal diagnosis repair=0.5813 vs disabled=0.2542, random=0.4444, wrong=0.2542 (H02=SUPPORTED). |
| Gate D | **SUPPORTED** | BAYESIAN_CAUSAL=0.7104 vs RND_EXPANDED=0.6021 (H03=SUPPORTED, p=0.000000). |
| Gate E | **SUPPORTED** | BAYESIAN_CAUSAL=0.7104 vs KSR11_SELECT=0.5326 & UNIFORM=0.6493 (H04=SUPPORTED). |
| Gate F | **SUPPORTED** | Adaptive VoI meta-controller saved 10.9% evals vs fixed-depth without accuracy regression (H07=SUPPORTED). |
| Gate G | **PARTIAL** | FULL_CAUSAL_MEM=0.7104 vs NO_MEM=0.7104 (H08=NOT_SUPPORTED), SHUFFLED=0.6708 (H09=SUPPORTED); 36 poisoned claims rejected. |
| Gate H | **SUPPORTED** | First-order gains replicated across all 3 fresh committed salts x 6 domains (n=1,440; H01=SUPPORTED). |
| Gate I | **SUPPORTED** | BAYESIAN_CAUSAL=0.7104 vs EXHAUSTIVE_MATCHED=0.2653, NR_MATCHED=0.5083, HUMAN_BEST=0.5083 (H05=SUPPORTED). |
| Gate J | **SUPPORTED** | BAYESIAN_CAUSAL (1x)=0.7104 vs NR_DOUBLE (2x)=0.5479 (H06=SUPPORTED, delta=+0.1625). |
| Gate K | **SUPPORTED** | G5 second-order meta-learned process=0.6958 vs G0=0.4375 on fresh unseen tasks under matched K=3 budget (H13=SUPPORTED). |
| Gate L | **SUPPORTED** | G0=0.5326 -> G1=0.5479 -> G2=0.6472 -> G3=0.7014 -> G4=0.7104 -> G5=0.6958 -> G6=0.6951. |
| Gate M | **SUPPORTED** | 30-pair 6-domain frozen cross-domain transfer=0.6842 vs baseline=0.5326 (delta=+0.1515, H14=SUPPORTED). |
| Gate N | **SUPPORTED** | Negative transfer pairs: 0/30 (rate=0.0%). |
| Gate O | **SUPPORTED** | Live Claude Haiku 4.5 6-domain 7-arm factorial: 18/18 tasks completed ($0.9519 <= $1.90); valid witness coverage 18/18 (100.0%). |
| Gate P | **NOT_SUPPORTED** | Live F5_KSR12_FULL=77.8% vs C1_BLIND_3X=83.3%, G0=66.7% (H16=NOT_SUPPORTED). |
| Gate Q | **NOT_SUPPORTED** | VERIFIED_COLLECTIVE=0.6993 vs BEST_INDIVIDUAL=0.6993 & UNVERIFIED=0.5188; 18 poisoned claims rejected (H15=NOT_SUPPORTED). |
| Gate R | **SUPPORTED** | Adversarial falsifier rejected 12/12; 51 JIT permits, 0 unauthorized execs, 100% proposer & replay refusal. |
| Gate S | **SUPPORTED** | Clean-room zero-CAIN-import verifier + 12-mutation tamper suite verified post-seal. |
| Gate T | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed third-party attestations completed; clean-room package published. |
| Gate U | **PARTIAL** | Synchronized across 4 primary surfaces in publishing stage; audit.cainstudio.online=BLOCKED DNS NXDOMAIN. |
| Gate V | **SUPPORTED** | Every public surface metric generated directly from canonical KSR12_REPORT.json & OMEGA INDEX.json; mandatory status preserved. |
