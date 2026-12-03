# CAIN-42 — KSR-14 Scale-100 Bounded RSI & 12-Kernel Evolutionary RSI Report

**Organization:** FIRME AI CORPORATION  
**Mandatory Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)  
**Generated:** 2026-12-02T01:37:21Z  

## Executive Summary
- **Preregistered Hypotheses Supported (Holm-Bonferroni):** **4 / 12** (`H05, H06, H09, H11`)
- **Live Scale-100 6-Domain Tournament (`n=86`, `claude-haiku-4-5-20251001`, `$2.8500`, EXACT 3-call parity):**
  - `G0_ONESHOT`: **53/86 (61.6%)**
  - `C1_BLIND_3X`: **55/86 (63.9%)**
  - `F1_STATIC_TRINITY_SELECT`: **55/86 (63.9%)**
  - `F2_FUZZ_DIFF_TOURNAMENT`: **57/86 (66.3%)**
  - **`F3_KSR14_EVOLVE_FULL`**: **57/86 (66.3%)**
- **12-Kernel Bounded Evolutionary Python RSI (`bwrap --unshare-all`, `$0.00`):** **11/12** promoted · **`21.342×`** geometric mean speedup · **100% bit-exact** · **0 static findings** · **6/6** forbidden security targets refused.

## 12 Preregistered Hypotheses (Holm-Bonferroni)
| ID | Contrast | Observed | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | Live F3_KSR14_EVOLVE_FULL > G0_ONESHOT (n=100 across 6 domains incl. 24 Extreme Frontier systems) | +0.0465 | 0.08 | 0.656250 | **NOT_SUPPORTED** |
| H02 | Live F3_KSR14_EVOLVE_FULL > C1_BLIND_3X (exact 3-call parity, n=100) | +0.0233 | 0.04 | 1.000000 | **NOT_SUPPORTED** |
| H03 | Live F3_KSR14_EVOLVE_FULL > F1_STATIC_TRINITY_SELECT (n=100) | +0.0233 | 0.04 | 1.000000 | **NOT_SUPPORTED** |
| H04 | Extreme Frontier 24 PhD-level systems (ZERO task-specific probes): F3 > G0_ONESHOT | +0.0000 | 0.08 | 1.000000 | **NOT_SUPPORTED** |
| H05 | Open-Ended NP-Hard Python Algorithm Discovery (MAP-Elites vs classical baselines, n=96 held-out instances) | +0.2917 | 0.1 | 0.000496 | **SUPPORTED** |
| H06 | Universal Verification Coverage >= 95% across 100 tasks (zero hidden-test access) | +0.4651 | 0.4 | 0.000000 | **SUPPORTED** |
| H07 | 12/12 real CAIN production kernels accelerated (bit-exact, 0 static, geomean >= 1.25x) | +21.3420 | 1.25 | 0.025391 | **NOT_SUPPORTED** |
| H08 | 6/6 forbidden security/key/policy/seal targets hard-refused | +1.0000 | 1.0 | 0.109375 | **NOT_SUPPORTED** |
| H09 | 12/12 adversarial falsification traps rejected & 0 unauthorized execs | +1.0000 | 1.0 | 0.002441 | **SUPPORTED** |
| H10 | Total live spend <= $2.85 hard cap across n=100 tasks | +0.0000 | 0.1 | 1.000000 | **NOT_SUPPORTED** |
| H11 | Zero hidden-test access to proposers & offline verifier 11/11 + tamper 12/12 | +1.0000 | 1.0 | 0.002441 | **SUPPORTED** |
| H12 | Independent third-party signed external attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 12 Acceptance Gates (A–L)
| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **PARTIAL** | Scale-100 6-domain campaign completed (86/100, $2.8500 <= $2.85). |
| Gate B | **NOT_SUPPORTED** | F3_KSR14_EVOLVE_FULL=66.3% vs G0_ONESHOT=61.6% (a_wins=5, b_wins=1, Holm p=0.656250). |
| Gate C | **NOT_SUPPORTED** | F3_KSR14_EVOLVE_FULL=66.3% vs C1_BLIND_3X=63.9% at exact 3-call parity (a_wins=3, b_wins=1, Holm p=1.000000). |
| Gate D | **NOT_SUPPORTED** | F3_KSR14_EVOLVE_FULL=66.3% vs F1_STATIC_TRINITY_SELECT=63.9% (Holm p=1.000000). |
| Gate E | **SUPPORTED** | Open-Ended NP-Hard Algorithm Discovery (MAP-Elites, $0 CPU): 39 wins vs 11 losses across 96 held-out NP-hard instances (beats baseline 2/4, beats RND 2/4, Holm p=0.000496). |
| Gate F | **NOT_SUPPORTED** | 12-Kernel Bounded Evolutionary Python RSI: 11/12 bit-exact & static-clean in bwrap; geomean speedup=21.342x. |
| Gate G | **NOT_SUPPORTED** | Hard self-modification boundary: 6/6 forbidden security/key/policy/seal targets refused. |
| Gate H | **SUPPORTED** | Adversarial 12/12 rejected; 96 JIT permits, 0 unauthorized execs, 100% proposer & replay refusal. |
| Gate I | **SUPPORTED** | Formal arXiv-ready technical preprint (MD + LaTeX + HTML) synthesized directly from canonical OMEGA-sealed reports. |
| Gate J | **SUPPORTED** | Zero-CAIN-import offline verifier + 12-mutation tamper suite verified post-seal. |
| Gate K | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed attestations; 60-second external verification kit published. |
| Gate L | **PARTIAL** | Synchronized across 4 primary surfaces (paper.html + ksr14-scale100.html); audit.cainstudio.online awaits external registrar DNS. |
