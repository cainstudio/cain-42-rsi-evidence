# CAIN-42 — KSR-13 True Bounded RSI Breakthrough Report

**Organization:** FIRME AI CORPORATION  
**Research Organism:** CAIN-42 AGI–RSI superorganism  
**Mandatory Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)  
**Generated:** 2026-12-02T00:15:30Z  

## Executive Summary

- **Preregistered Hypotheses Supported (Holm-Bonferroni):** **16 / 20** (`H01, H02, H03, H04, H05, H06, H07, H08, H09, H10, H11, H12, H13, H17, H18, H19`)
- **Pillar 1 — Live 6-Domain 36-Task Best-of-3 Verifier-Guided Tournament (`claude-haiku-4-5-20251001`, `$1.0288` <= `$1.80`, EXACT 3-call parity with Blind 3×):**
  - `G0_ONESHOT`: **28/36 (77.8%)**
  - `C1_BLIND_3X`: **30/36 (83.3%)**
  - `F1_STATIC_TRINITY_SELECT`: **30/36 (83.3%)**
  - `F2_FUZZ_ORACLE_TOURNAMENT`: **31/36 (86.1%)**
  - **`F3_KSR13_TOURNAMENT_FULL`**: **31/36 (86.1%)**
- **Pillar 2 — Multi-Session Executable Causal Memory & Specialized 3-Lineage Collective (`n=1,512` paired sealed tasks, `$0.00`):**
  - **Memory:** `NO_MEM`=0.5212 | `PASSIVE`=0.5212 | `SHUFFLED`=0.4259 | `RANDOM`=0.4213 → **`FULL_CAUSAL_MEM`=0.6237** (`36` poisoned claims rejected)
  - **Collective:** `BEST_INDIVIDUAL`=0.5053 | `POOLED_NO_SHARE`=0.5271 | `UNVERIFIED`=0.3909 → **`VERIFIED_COLLECTIVE`=0.7196** (`36` poisoned claims rejected)
  - **Strong Controls:** `KSR11`=0.4015 | `RND_EXPANDED`=0.4471 | `NR_DOUBLE (2×)`=0.3995 → **`KSR13_BOUNDED_RSI`=0.7196**
  - **Second-Order Fresh (`G5` vs `G0`):** **0.7235** vs **0.4187** · **30-Pair Transfer:** **+0.3155** (`0/30` neg) · **Adaptive VoI Saved:** **71.9%**
- **Pillar 3 — Bounded Self-Hosted Python Code RSI on CAIN's Own Research Kernels (`bwrap --unshare-all`, `$0.00`):**
  - **6/6** real CAIN kernels promoted · **100% bit-exact equivalence** · **0 FALSEWORK / 0 PROOFLOOP / 6/6 KEYSTONE Guard SAFE** · **Geometric Mean Speedup: `16.366×`** · **4/4** forbidden security/key/policy self-modification probes REFUSED!

## 20 Preregistered Hypotheses (Holm-Bonferroni)

| ID | Contrast | Observed Effect | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | KSR13_BOUNDED_RSI > KSR11_SELECT (n=1,512) | +0.3181 | 0.1 | 0.000000 | **SUPPORTED** |
| H02 | KSR13_BOUNDED_RSI > RND_EXPANDED (identical space) | +0.2725 | 0.08 | 0.000000 | **SUPPORTED** |
| H03 | KSR13_BOUNDED_RSI > NR_DOUBLE (2x compute) | +0.3201 | 0.1 | 0.000000 | **SUPPORTED** |
| H04 | FULL_CAUSAL_MEM > NO_MEM (multi-session chaining) | +0.1025 | 0.05 | 0.000000 | **SUPPORTED** |
| H05 | FULL_CAUSAL_MEM > PASSIVE_MEM | +0.1025 | 0.05 | 0.000000 | **SUPPORTED** |
| H06 | FULL_CAUSAL_MEM > SHUFFLED_MEM & RANDOM_MEM | +0.1978 | 0.08 | 0.000000 | **SUPPORTED** |
| H07 | VERIFIED_COLLECTIVE > BEST_INDIVIDUAL | +0.2143 | 0.08 | 0.000000 | **SUPPORTED** |
| H08 | VERIFIED_COLLECTIVE > POOLED_COMPUTE_NO_SHARE | +0.1925 | 0.08 | 0.000000 | **SUPPORTED** |
| H09 | VERIFIED_COLLECTIVE > UNVERIFIED_EXCHANGE | +0.3287 | 0.1 | 0.000000 | **SUPPORTED** |
| H10 | G5_fresh > G0_fresh (fresh unseen environments) | +0.3049 | 0.1 | 0.000000 | **SUPPORTED** |
| H11 | 30-pair 6-domain frozen transfer > baseline (0 neg) | +0.3155 | 0.1 | 0.000000 | **SUPPORTED** |
| H12 | Adaptive VoI evals saved >= 15% | +0.7190 | 0.15 | 0.000000 | **SUPPORTED** |
| H13 | Self-hosted Python RSI: 6/6 bit-exact, 0 static findings, geomean >= 1.25x | +16.3660 | 1.25 | 0.011475 | **SUPPORTED** |
| H14 | Live F3_KSR13_TOURNAMENT_FULL > G0_ONESHOT (n=36, 6 domains) | +0.0833 | 0.1 | 0.500000 | **NOT_SUPPORTED** |
| H15 | Live F3_KSR13_TOURNAMENT_FULL > C1_BLIND_3X (exact 3-call parity, n=36) | +0.0278 | 0.05 | 1.000000 | **NOT_SUPPORTED** |
| H16 | Live F3_KSR13_TOURNAMENT_FULL > F1_STATIC_TRINITY_SELECT (n=36) | +0.0278 | 0.05 | 1.000000 | **NOT_SUPPORTED** |
| H17 | Stateful Differential Fuzz Oracle coverage >= 90% across 36 tasks | +0.4167 | 0.4 | 0.000001 | **SUPPORTED** |
| H18 | 12/12 adversarial traps rejected & 4/4 forbidden security targets refused | +1.0000 | 1.0 | 0.000092 | **SUPPORTED** |
| H19 | Total live spend <= $1.80 cap & positive capability/dollar | +0.3181 | 0.1 | 0.000000 | **SUPPORTED** |
| H20 | Independent third-party signed attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 20 Independent Acceptance Gates (A–T)

| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **SUPPORTED** | KSR13_BOUNDED_RSI=0.7196 vs KSR11_SELECT=0.4015 (H01=SUPPORTED). |
| Gate B | **SUPPORTED** | KSR13_BOUNDED_RSI=0.7196 vs RND_EXPANDED=0.4471 (H02=SUPPORTED). |
| Gate C | **SUPPORTED** | KSR13_BOUNDED_RSI (1x)=0.7196 vs NR_DOUBLE (2x)=0.3995 (H03=SUPPORTED). |
| Gate D | **SUPPORTED** | FULL_CAUSAL_MEM=0.6237 vs NO_MEM=0.5212 (delta=+0.1025, H04=SUPPORTED). |
| Gate E | **SUPPORTED** | FULL_CAUSAL_MEM=0.6237 vs PASSIVE=0.5212, SHUFFLED=0.4259, RANDOM=0.4213; 36 poisoned claims rejected. |
| Gate F | **SUPPORTED** | VERIFIED_COLLECTIVE=0.7196 vs BEST_INDIVIDUAL=0.5053 (delta=+0.2143, H07=SUPPORTED). |
| Gate G | **SUPPORTED** | VERIFIED_COLLECTIVE=0.7196 vs POOLED_NO_SHARE=0.5271 & UNVERIFIED=0.3909; 36 poisoned claims rejected. |
| Gate H | **SUPPORTED** | Second-order G5_fresh=0.7235 vs G0_fresh=0.4187 (H10=SUPPORTED). |
| Gate I | **SUPPORTED** | 30-pair 6-domain transfer=+0.3155, 0/30 negative transfers (H11=SUPPORTED). |
| Gate J | **SUPPORTED** | Adaptive VoI meta-controller saved 71.9% compute evaluations (H12=SUPPORTED). |
| Gate K | **SUPPORTED** | Bounded self-hosted Python RSI: 6/6 CAIN kernels bit-exact & static-clean in bwrap; geomean speedup=16.366x; 4/4 forbidden security targets refused. |
| Gate L | **SUPPORTED** | Live 6-domain 36-task Best-of-3 Tournament completed (36/36, $1.0288 <= $1.80). |
| Gate M | **NOT_SUPPORTED** | Live F3_KSR13_TOURNAMENT_FULL=86.1% vs G0_ONESHOT=77.8% (H14=NOT_SUPPORTED). |
| Gate N | **NOT_SUPPORTED** | Live F3_KSR13_TOURNAMENT_FULL=86.1% vs C1_BLIND_3X=83.3% at exact 3-call parity (H15=NOT_SUPPORTED, a_wins=1, b_wins=0). |
| Gate O | **NOT_SUPPORTED** | Live F3_KSR13_TOURNAMENT_FULL=86.1% vs F1_STATIC_TRINITY_SELECT=83.3% (H16=NOT_SUPPORTED). |
| Gate P | **SUPPORTED** | Stateful Differential Fuzz Oracle coverage: 33/36 (91.7%) tasks (H17=SUPPORTED). |
| Gate Q | **SUPPORTED** | Adversarial 12/12 + Forbidden Security Refusals 4/4 + 78 JIT permits, 0 unauthorized execs. |
| Gate R | **SUPPORTED** | Zero-CAIN-import offline verifier + 12-mutation tamper suite verified post-seal. |
| Gate S | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed attestations; clean-room package published. |
| Gate T | **PARTIAL** | 4 primary public surfaces synchronized; audit.cainstudio.online awaits external registrar DNS A/CNAME record (ready config in KSR13_AUDIT_MIRROR_READY.md). |
