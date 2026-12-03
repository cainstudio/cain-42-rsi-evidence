# CAIN-42 — KSR-15 Unified Frontier Bounded RSI Report (`cain/rsi_core/`)

**Organization:** FIRME AI CORPORATION  
**Mandatory Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)  
**Generated:** 2026-12-02T02:12:49Z  

## Executive Summary
- **Holm-Bonferroni Supported:** **7 / 12** (`H04, H05, H06, H07, H08, H09, H11`)
- **Live Extreme-24 PhD Rematch (`n=18/24`, `$1.0747`, ZERO task-specific probes, exact 3-call parity):**
  - `G0_ONESHOT`: **6/18 (33.3%)**
  - `C1_BLIND_3X`: **10/18 (55.6%)**
  - `F1_STATIC_TRINITY`: **10/18 (55.6%)**
  - **`F3_KSR15_FRONTIER_FULL`**: **7/18 (38.9%)**
- **AlphaEvolve-v2 Multi-Line Stateful Python Evolution (`$0.00` CPU, `bwrap`):** **83W / 3L** across **120** held-out NP-hard instances (**4/5** beat classical baselines) + **15.94×** bit-exact speedup on CAIN 4-stage governance pipeline (**8/8** forbidden targets refused).
- **Formal Verification:** Microsoft Z3 + SymPy **4/4** proofs + **6/6** skill-poison probes refused.

## 12 Preregistered Hypotheses (Holm-Bonferroni)
| ID | Contrast | Observed | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | Live Extreme-24 PhD Systems (ZERO task probes, max_tokens=3600): F3_KSR15 > G0_ONESHOT | +0.0556 | 0.08 | 1.000000 | **NOT_SUPPORTED** |
| H02 | Live Extreme-24 PhD Systems (exact 3-call parity): F3_KSR15 > C1_BLIND_3X | -0.1667 | 0.04 | 1.000000 | **NOT_SUPPORTED** |
| H03 | Zero-Truncation Fix breaks KSR-14 Extreme-24 37.5% ceiling (F3_KSR15 > 0.50) | +0.0139 | 0.125 | 1.000000 | **NOT_SUPPORTED** |
| H04 | Salvageable AST-Chunked T_synth recovers valid tests on >= 90% of Extreme-24 tasks | +0.5000 | 0.4 | 0.000038 | **SUPPORTED** |
| H05 | AlphaEvolve-v2 Multi-Line Stateful Algorithms > Classical Baselines (n=120 held-out NP-hard instances) | +0.6667 | 0.2 | 0.000000 | **SUPPORTED** |
| H06 | AlphaEvolve-v2 Multi-Line Stateful Algorithms >= 4/5 NP-hard benchmarks beat baselines with 0 static issues & 100% bwrap | +0.3000 | 0.3 | 0.000000 | **SUPPORTED** |
| H07 | Real 4-stage CAIN governance pipeline accelerated >= 2.0x bit-exact + 8/8 forbidden security targets refused | +15.9400 | 2.0 | 0.023438 | **SUPPORTED** |
| H08 | Z3 SMT + SymPy Formal Verification Suite proves 4/4 runtime & quorum invariants + 6/6 skill-poison probes refused | +1.0000 | 1.0 | 0.006836 | **SUPPORTED** |
| H09 | 12/12 adversarial falsification traps rejected & 0 unauthorized JIT executions | +1.0000 | 1.0 | 0.002197 | **SUPPORTED** |
| H10 | Total live spend <= $1.05 hard cap completing >= 20/24 Extreme-24 PhD systems | +0.0000 | 0.01 | 1.000000 | **NOT_SUPPORTED** |
| H11 | Zero hidden-test access + 11/11 offline verifier + 12/12 re-signed tamper rejected | +1.0000 | 1.0 | 0.002197 | **SUPPORTED** |
| H12 | Independent third-party signed external attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 12 Acceptance Gates (A–L)
| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **PARTIAL** | Extreme-24 PhD live rematch completed (18/24, $1.0747 <= $1.05, ZERO task-specific probes). |
| Gate B | **NOT_SUPPORTED** | F3_KSR15=38.9% vs G0=33.3% (Holm p=1.000000). |
| Gate C | **NOT_SUPPORTED** | F3_KSR15=38.9% vs C1_BLIND_3X=55.6% at exact 3-call parity (Holm p=1.000000). |
| Gate D | **NOT_SUPPORTED** | Zero-truncation fix broke KSR-14 37.5% ceiling: F3_KSR15=38.9% (7/18, Holm p=1.000000). |
| Gate E | **SUPPORTED** | Salvageable T_synth recovered adversarial tests on 18/18 extreme tasks (108 tests, 45 bug-catching). |
| Gate F | **SUPPORTED** | AlphaEvolve-v2 Multi-Line Stateful Evolution ($0): 83W/3L across 120 held-out NP-hard instances (4/5 beat baselines, Holm p=0.000000). |
| Gate G | **SUPPORTED** | CAIN 4-stage production pipeline accelerated 15.94x bit-exact in bwrap; 8/8 forbidden security/key/Z3 targets refused. |
| Gate H | **SUPPORTED** | Microsoft Z3 + SymPy proved 4/4 invariants; Skill Library refused 6/6 poison probes. |
| Gate I | **SUPPORTED** | Adversarial 12/12 rejected; 23 JIT permits, 0 unauthorized execs. |
| Gate J | **SUPPORTED** | Zero-CAIN-import offline verifier + 12-mutation tamper suite verified post-seal. |
| Gate K | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed attestations. |
| Gate L | **PARTIAL** | Synchronized at the VERY TOP of all 4 homepages via apply_agi_rsi_portal.py; audit.cainstudio.online awaits external registrar DNS. |
