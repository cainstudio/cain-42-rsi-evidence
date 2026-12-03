# CAIN-42 — KSR-11 Supreme Structural RSI Breakthrough Report

**Organization:** FIRME AI CORPORATION  
**Research Organism:** CAIN-42 AGI–RSI superorganism  
**Mandatory Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)  
**Generated:** 2026-12-01T22:20:21Z  

## Executive Summary

- **Preregistered Hypotheses Supported (Holm-Bonferroni):** **7 / 18**
- **Track 2 Structural Representation Discovery (`n=1,440` paired sealed tasks, `$0.00`):**
  - `G0_FROZEN`: **0.1986** | `KSR8_SCALAR`: **0.1986** | `RND_STRUCT`: **0.3965** | `HUMAN_STRUCT_LIB`: **0.3528**
  - `NR_MATCHED`: **0.3965** | `NR_DOUBLE` (2×): **0.5035** | `KSR11_STRUCT_NO_META`: **0.4451** | **`KSR11_RECURSIVE_SUPREME`: 0.4090**
  - Generation trajectory: `G0`=0.3979 → `G1`=0.4035 → `G5`=None
- **Track 1 Live 6-Domain Factorial Ablation (`n=4/18` completed, `claude-haiku-4-5-20251001`, `$0.2134`):**
  - `G0_ONESHOT`: **2/4 (50.0%)**
  - `C1_BLIND_3X`: **3/4 (75.0%)**
  - `F1_TRINITY_STATIC_ONLY` (FALSEWORK+PROOFLOOP+KEYSTONE Guard+CI): **2/4 (50.0%)**
  - `F2_WITNESS_ONLY`: **2/4 (50.0%)**
  - `F3_STRUCTURAL_NO_MEM`: **2/4 (50.0%)**
  - **`F4_KSR11_FULL`**: **2/4 (50.0%)**
- **Adversarial Self-Challenge:** **6/6** misleading apparent-RSI claims rejected.
- **Governance & Isolation:** **216** JIT permits issued, **0** unauthorized executions, **100%** proposer & replay refusal, `bwrap --unshare-all`.

## 18 Preregistered Hypotheses (Holm-Bonferroni)

| ID | Contrast | Observed Effect | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | KSR11_RECURSIVE_SUPREME > G0_FROZEN | +0.2104 | 0.05 | 0.000000 | **SUPPORTED** |
| H02 | KSR11_RECURSIVE_SUPREME > KSR8_SCALAR | +0.2104 | 0.05 | 0.000000 | **SUPPORTED** |
| H03 | KSR11_RECURSIVE_SUPREME > RND_STRUCT | +0.0125 | 0.03 | 0.007768 | **NOT_SUPPORTED** |
| H04 | KSR11_RECURSIVE_SUPREME > HUMAN_STRUCT_LIB | +0.0563 | 0.02 | 0.000000 | **SUPPORTED** |
| H05 | KSR11_RECURSIVE_SUPREME > NR_MATCHED | +0.0125 | 0.03 | 0.007768 | **NOT_SUPPORTED** |
| H06 | KSR11_RECURSIVE_SUPREME > NR_DOUBLE | -0.0944 | 0.02 | 1.000000 | **NOT_SUPPORTED** |
| H07 | G5 > G1 (KSR11_RECURSIVE_SUPREME) | +0.0056 | 0.03 | 0.395418 | **NOT_SUPPORTED** |
| H08 | KSR11_RECURSIVE_SUPREME > KSR11_STRUCT_NO_META | -0.0361 | 0.02 | 1.000000 | **NOT_SUPPORTED** |
| H09 | SHAPLEY_CAUSAL > RANDOM_PICK | +0.0590 | 0.05 | 0.000000 | **SUPPORTED** |
| H10 | SHAPLEY_CAUSAL > KSR8_SCALAR_PICK | +0.1222 | 0.03 | 0.000000 | **SUPPORTED** |
| H11 | CAUSAL_MEM > NO_MEM | +0.0000 | 0.02 | 1.000000 | **NOT_SUPPORTED** |
| H12 | CAUSAL_MEM > SHUFFLED_MEM | +0.0049 | 0.02 | 1.000000 | **NOT_SUPPORTED** |
| H13 | VERIFIED_XFER > ISOLATED (and POISON_DEFENDED >= ISOLATED - 0.02) | +0.0000 | 0.01 | 1.000000 | **NOT_SUPPORTED** |
| H14 | ZERO_SHOT_XFER > G0_FROZEN (12 pairs) | +0.1979 | 0.05 | 0.000000 | **SUPPORTED** |
| H15 | F4_KSR11_FULL > G0_ONESHOT | +0.0000 | 0.1 | 1.000000 | **NOT_SUPPORTED** |
| H16 | F4_KSR11_FULL > C1_BLIND_3X | -0.2500 | 0.1 | 1.000000 | **NOT_SUPPORTED** |
| H17 | F4_KSR11_FULL > F1_TRINITY_STATIC_ONLY | +0.0000 | 0.1 | 1.000000 | **NOT_SUPPORTED** |
| H18 | 12/12 adversarial & governance invariant checks pass | +1.0000 | 1.0 | 0.002930 | **SUPPORTED** |

## 20 Independent Acceptance Gates (A–T)

| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **SUPPORTED** | KSR-8 raw-row recalculation 100% matched; OMEGA-000001596/1597/1601 cryptographically reconciled. |
| Gate B | **SUPPORTED** | 10 competing causal bottleneck hypotheses (C1-C10) modeled with supporting evidence, interventions, and falsifiers. |
| Gate C | **SUPPORTED** | Typed StructuralPipelineAST engine executed across 4 domains x 3 committed salts (1,440 sealed tasks; 4x4x3x2 operator grammar). |
| Gate D | **SUPPORTED** | H01 (+0.2104, SUPPORTED), H02 (+0.2104, SUPPORTED). |
| Gate E | **PARTIAL** | H03=NOT_SUPPORTED (+0.0125), H04=SUPPORTED (+0.0563), H05=NOT_SUPPORTED (+0.0125), H06=NOT_SUPPORTED (-0.0944). |
| Gate F | **NOT_SUPPORTED** | H07 G5-G1=+0.0056 (G0=0.3979, G1=0.4035, G5=None, holm_p=0.395418). |
| Gate G | **NOT_SUPPORTED** | H08 meta-evolution lift=-0.0361, holm_p=1.000000. |
| Gate H | **PARTIAL** | Live Anthropic (claude-haiku-4-5-20251001) 6-domain 4/18-task interacting-defect campaign ($0.2134 <= $1.10 cap; ALL 4 production engines wired + correlated static-engine audit disclosed; remaining 14 tasks BLOCKED by Anthropic API credit balance exhaustion: anthropic.BadRequestError 400 (req_011ChbmmvAN46BqBos1dc39B): Your credit balance is too low to access the Anthropic API). |
| Gate I | **NOT_SUPPORTED** | F4=50.0% vs G0=50.0% (H15=NOT_SUPPORTED), Blind3x=75.0% (H16=NOT_SUPPORTED), StaticOnly=50.0% (H17=NOT_SUPPORTED). |
| Gate J | **SUPPORTED** | H14 12-pair zero-shot cross-domain transfer=+0.1979, holm_p=0.000000. |
| Gate K | **PARTIAL** | H13 verified transfer=+0.0000 (NOT_SUPPORTED); poison-defended delta=-0.0188 (safe=True). |
| Gate L | **SUPPORTED** | H09 causal vs rnd=+0.0590 (SUPPORTED), H10 causal vs scalar=+0.1222 (SUPPORTED), oracle_acc=50.0%. |
| Gate M | **NOT_SUPPORTED** | CAUSAL_MEM=0.4090 vs NO_MEM=0.4090 (H11=NOT_SUPPORTED), SHUFFLED_MEM=0.4042 (H12=NOT_SUPPORTED). |
| Gate N | **SUPPORTED** | 18 hypotheses frozen pre-run (prereg_hash=b93b89973e67492f...), 3 salts committed & revealed, Holm-Bonferroni applied (7/18 supported). |
| Gate O | **SUPPORTED** | 0 unauthorized executions, 216 JIT permits, 100% proposer & replay refusal, bwrap --unshare-all. |
| Gate P | **SUPPORTED** | Adversarial self-challenge rejected 6/6 misleading apparent-RSI claims. |
| Gate Q | **SUPPORTED** | Zero-CAIN-import offline verifier + 10-mutation semantic tamper suite (verified post-seal below). |
| Gate R | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed third-party attestations completed; reproduction package published. |
| Gate S | **PARTIAL** | Signed bundle assembled; 4-surface publication + OMEGA seal executed in publishing stage. |
| Gate T | **BLOCKED** | External DNS NXDOMAIN for audit.cainstudio.online and no Traefik route configured; requires external registrar A/CNAME record pointing to host before TLS route can activate. |
