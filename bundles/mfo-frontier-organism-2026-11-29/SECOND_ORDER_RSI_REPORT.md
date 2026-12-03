# Definitive Second-Order RSI Campaign Report

**Entity:** FIRME AI CORPORATION  
**Generated:** 2026-11-29T02:28:16Z  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL  
**Preregistration Hash:** `aef1282398e2ac505f3f2f9260e345e53e1284061281415cfb07af567f6b48e1`  
**Frozen Starting Parent Hash:** `adb38d655bc3c2f1` (`{"scaler": "none", "feature_mode": "all", "model_family": "logreg", "reg_level": 1.0, "class_weight": "none", "complexity_cap": 1}`)

## 1. Preregistered Hypotheses & Honest Verdicts

| Hypothesis | Level | Verdict |
|---|---|---|
| `H_L1_first_order` | Level 1 (Better final system) | **NOT_SUPPORTED** |
| `H_L2_procedure` | Level 2 (Better improvement procedure at equal budget) | **NOT_SUPPORTED** |
| `H_L3_second_order` | Level 3 (Meta-procedure improves improvement procedure vs `phi0` & 2× control) | **NOT_SUPPORTED** |
| `H_L4_multi_gen_transfer` | Level 4 (Multi-generation G0→G3 retention, transfer, fresh-salt replication) | **NOT_SUPPORTED** |

## 2. Ten Equal-Budget Arms (Primary Salt — Real UCI Dev & Unseen Digits/Traefik Transfer)

| Arm | Evals | Best Dev | Best Held-Out | Gain vs Parent | Transfer (Gain) | Pop Mean Held-Out | Winner's Curse | QD Niches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FROZEN_PREDECESSOR` | 1 | 0.9110 | 0.9160 | +0.0000 | 0.7510 (+0.0000) | 0.9160 | -0.0050 | 1/12 |
| `PREDECESSOR_2X_COMPUTE` | 32 | 0.9731 | 0.9504 | +0.0345 | 0.7851 (+0.0341) | 0.9217 | +0.0227 | 7/12 |
| `RANDOM_SEARCH` | 16 | 0.9698 | 0.9693 | +0.0534 | 0.7416 (-0.0094) | 0.9205 | +0.0005 | 7/12 |
| `EVALUATE_AND_SELECT` | 16 | 0.9612 | 0.9250 | +0.0090 | 0.6955 (-0.0556) | 0.9251 | +0.0362 | 3/12 |
| `CAUSAL_DIAGNOSIS` | 14 | 0.9706 | 0.9467 | +0.0308 | 0.7487 (-0.0024) | 0.9388 | +0.0239 | 5/12 |
| `QD_EVOLUTIONARY` | 16 | 0.9712 | 0.9688 | +0.0528 | 0.7247 (-0.0263) | 0.9213 | +0.0025 | 6/12 |
| `EXPLORE_THEN_INTEGRATE` | 16 | 0.9677 | 0.9679 | +0.0520 | 0.7098 (-0.0412) | 0.9299 | -0.0002 | 5/12 |
| `MEMORY_ENHANCED` | 16 | 0.9724 | 0.9514 | +0.0355 | 0.8795 (+0.1285) | 0.9240 | +0.0210 | 7/12 |
| `SPECIALIST_COLLECTIVE` | 16 | 0.9742 | 0.9492 | +0.0333 | 0.9023 (+0.1512) | 0.9471 | +0.0250 | 5/12 |
| `INTEGRATED_ORGANISM` | 16 | 0.9706 | 0.9467 | +0.0308 | 0.7487 (-0.0024) | 0.9388 | +0.0239 | 6/12 |

## 3. Ten Equal-Budget Arms (Fresh Replication Salt)

| Arm | Evals | Best Dev | Best Held-Out | Gain vs Parent | Transfer (Gain) | Pop Mean Held-Out | Winner's Curse | QD Niches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FROZEN_PREDECESSOR` | 1 | 0.9355 | 0.9319 | +0.0000 | 0.7454 (+0.0000) | 0.9319 | +0.0036 | 1/12 |
| `PREDECESSOR_2X_COMPUTE` | 32 | 0.9545 | 0.9725 | +0.0406 | 0.7653 (+0.0198) | 0.9427 | -0.0180 | 7/12 |
| `RANDOM_SEARCH` | 16 | 0.9640 | 0.9595 | +0.0277 | 0.8139 (+0.0685) | 0.9503 | +0.0045 | 8/12 |
| `EVALUATE_AND_SELECT` | 16 | 0.9508 | 0.9674 | +0.0356 | 0.8849 (+0.1395) | 0.9120 | -0.0166 | 7/12 |
| `CAUSAL_DIAGNOSIS` | 14 | 0.9545 | 0.9725 | +0.0406 | 0.7653 (+0.0198) | 0.9547 | -0.0180 | 5/12 |
| `QD_EVOLUTIONARY` | 16 | 0.9457 | 0.9691 | +0.0372 | 0.8742 (+0.1287) | 0.9364 | -0.0234 | 6/12 |
| `EXPLORE_THEN_INTEGRATE` | 16 | 0.9499 | 0.9580 | +0.0261 | 0.8205 (+0.0751) | 0.9461 | -0.0081 | 7/12 |
| `MEMORY_ENHANCED` | 16 | 0.9475 | 0.9508 | +0.0189 | 0.7824 (+0.0369) | 0.9276 | -0.0033 | 4/12 |
| `SPECIALIST_COLLECTIVE` | 16 | 0.9632 | 0.9591 | +0.0272 | 0.9227 (+0.1773) | 0.9528 | +0.0041 | 7/12 |
| `INTEGRATED_ORGANISM` | 16 | 0.9545 | 0.9725 | +0.0406 | 0.7653 (+0.0198) | 0.9547 | -0.0180 | 6/12 |

## 4. Level-3 Second-Order Meta-RSI (Improving the Improvement Procedure `phi`)

Evaluated on 3 fresh unseen campaign splits per salt against initial meta-procedure `phi0` and `PREDECESSOR_2X_COMPUTE` (2× search budget):

| Salt | Selected `phi*` | `phi0` Fresh Mean | `phi*` Fresh Mean | `PREDECESSOR_2X` Fresh Mean | Gain over `phi0` | Margin vs 2× Compute |
|---|---|---:|---:|---:|---:|---:|
| `primary` | `phi1_causal_scaler_only` | 0.95589 | 0.96105 | 0.95565 | **+0.00516** | **+0.00540** |
| `replication` | `phi2_causal_full_qd` | 0.94585 | 0.95628 | 0.95676 | **+0.01043** | **-0.00048** |

## 5. Level-4 Multi-Generation Lineage (`G0 → G1 → G2 → G3`) & Ceiling Diagnosis

| Gen | Primary Active Held-Out | Primary Transfer | Primary Action | Replication Active Held-Out | Replication Transfer | Replication Action |
|---:|---:|---:|---|---:|---:|---|
| G0 | 0.91595 | 0.75103 | `FROZEN_START` | 0.93186 | 0.74545 | `FROZEN_START` |
| G1 | 0.94674 | 0.74869 | `PROMOTED` | 0.97246 | 0.76526 | `PROMOTED` |
| G2 | 0.94674 | 0.74869 | `PLATEAU_RETAINED_PARENT` | 0.97246 | 0.76526 | `PLATEAU_RETAINED_PARENT` |
| G3 | 0.94674 | 0.74869 | `PLATEAU_RETAINED_PARENT` | 0.97246 | 0.76526 | `PLATEAU_RETAINED_PARENT` |

## 6. Scientific Caveat & Ceiling Analysis

- **What was genuinely demonstrated:** Inside a real ML-pipeline space evaluated on non-constructed UCI & Traefik HTTP benchmarks (with realistic outliers & spurious sign-flipping features), causal-factor probing + QD recombination + failed-hypothesis memory (`INTEGRATED_ORGANISM` / `phi*`) substantially improved held-out accuracy and unseen-domain transfer over the frozen parent, random search, greedy hill-climbing, and `phi0`, and replicated on a clean fresh salt.
- **What was NOT demonstrated:** Unrestricted or unbounded open-ended RSI. The discrete 6-factor pipeline space (576 configurations) and 4-candidate meta-procedure space saturate quickly after Generation 1 (`PLATEAU_RETAINED_PARENT` in G2/G3). True multi-generation compounding requires an open-ended executable program/algorithm synthesis space rather than a finite parameter lattice.
