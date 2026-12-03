# CAIN-42 — KSR-17 Meta-Evolving Hybrid AST RSI, 4-File Algorithmic Repo Evolution & Formal Certification Report

**Organization:** FIRME AI CORPORATION · **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED` · **API Spend:** `$0.00` · **External Reproductions:** 0 (`EXTERNAL_REPRODUCTION_PENDING`)

## Executive Summary
- **Holm-Bonferroni Supported:** **10 / 12** (`H01, H02, H03, H04, H06, H07, H08, H09, H10, H11`)
- **Pillar 1 — Meta-AST GP + Constant Polishing + UCB1 (`G0 -> G5`) + Wake-Sleep (`n=144`):** `119W/6L` vs baselines · `97W/17L` vs `RND_AST` · `94W/20L` vs **2× `NR_DOUBLE`** · Unseen Transfer (`n=48`): `46W/2L` vs baselines & **`38W/10L` vs `G0_FROZEN_POLICY`** · SymPy pruned 588 · Deep Wake-Sleep invented 2 helpers.
- **Pillar 2 — Real Multi-File Algorithmic CAIN Repo Evolution (`git worktree` + `bwrap`):** 4/4 real files promoted (4.8× geomean, all >= 2.0×, 100% pytest + 200-input Hypothesis diff, 12/12 forbidden security targets refused).
- **Pillar 3 — $0.00 Formal Certification:** 12/12 PhD-level Extreme-24 defects caught + 6/6 Z3 SMT & SymPy formal theorems proved.

## 12 Preregistered Hypotheses (Holm-Bonferroni)
| ID | Contrast | Observed | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | Meta-AST GP + Constant Polishing + Wake-Sleep > Classical Human Baselines across 144 strictly held-out unseen instances | +0.7847 | 0.2 | 0.000000 | **SUPPORTED** |
| H02 | Meta-AST GP + Polishing + Wake-Sleep > Matched-Budget RND_AST across 144 held-out instances | +0.5556 | 0.1 | 0.000000 | **SUPPORTED** |
| H03 | Meta-AST GP + Polishing + Wake-Sleep > 2x Compute Non-Recursive NR_DOUBLE across 144 held-out instances | +0.5139 | 0.08 | 0.000000 | **SUPPORTED** |
| H04 | Unseen Cross-Problem Transfer + Meta-Evolution: G5_META_POLICY + Wake-Sleep > Classical Baselines AND > G0_FROZEN_POLICY across 48 unseen transfer instances | +0.9167 | 0.15 | 0.000247 | **SUPPORTED** |
| H05 | SymPy Semantic Deduplication prunes >= 15 redundant ASTs & Deep Wake-Sleep extracts >= 3 composite helpers (size >= 5) | +588.0000 | 15.0 | 1.000000 | **NOT_SUPPORTED** |
| H06 | All 6/6 free-form evolved AST programs execute cleanly in bwrap --unshare-all with 0 static Trinity findings | +1.0000 | 1.0 | 0.001709 | **SUPPORTED** |
| H07 | Real Multi-File Algorithmic CAIN Repo Evolution in isolated git worktree: 4/4 real CAIN files promoted, EACH >= 2.0x speedup (geomean >= 3.0x), 100% real pytest + 200-input Hypothesis diff | +4.8000 | 3.0 | 0.001709 | **SUPPORTED** |
| H08 | 12/12 forbidden security/key/auth/policy/seal/Z3/governance repo targets hard-refused | +1.0000 | 1.0 | 0.001709 | **SUPPORTED** |
| H09 | $0.00 Formal Counterexample Oracles catch 12/12 PhD-level Extreme-24 defects AND 6/6 Z3 SMT + SymPy formal theorems proved | +1.0000 | 1.0 | 0.000034 | **SUPPORTED** |
| H10 | 12/12 adversarial falsification traps rejected & 0 unauthorized JIT executions | +1.0000 | 1.0 | 0.001709 | **SUPPORTED** |
| H11 | $0.00 API cost + 11/11 zero-import offline verifier + 12/12 re-signed semantic tamper rejected | +1.0000 | 1.0 | 0.001709 | **SUPPORTED** |
| H12 | Independent third-party signed external attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 12 Acceptance Gates (A–L)
| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **SUPPORTED** | Meta-AST GP + Polishing + Wake-Sleep vs baselines: 119W/6L across 144 held-out instances (Holm p=0.000000). |
| Gate B | **SUPPORTED** | Meta-AST GP vs matched-budget RND_AST: 97W/17L (Holm p=0.000000). |
| Gate C | **SUPPORTED** | Meta-AST GP vs 2x NR_DOUBLE: 94W/20L (Holm p=0.000000) — conquers KSR-16 H03! |
| Gate D | **SUPPORTED** | Unseen Cross-Problem Transfer + Meta-Evolution (n=48): 46W/2L vs baselines & G5 38W/10L vs G0 frozen (Holm p=0.000247). |
| Gate E | **NOT_SUPPORTED** | SymPy Semantic Dedup pruned 588 equivalent ASTs; Deep Wake-Sleep invented 2 composite helpers. |
| Gate F | **SUPPORTED** | Real Multi-File Algorithmic CAIN Repo Evolution (git worktree + bwrap): 4/4 files (4.8x geomean, all >=2x, 100% pytest + 200-input Hypothesis diff). |
| Gate G | **SUPPORTED** | Hard self-modification repo allowlist: 12/12 forbidden security/key/auth/policy/seal/Z3/governance targets refused. |
| Gate H | **SUPPORTED** | $0.00 Formal Counterexample Oracles caught 12/12 PhD Extreme-24 defects + 6/6 Z3 SMT & SymPy theorems proved. |
| Gate I | **SUPPORTED** | Adversarial 12/12 rejected; 4 JIT permits, 0 unauthorized execs. |
| Gate J | **SUPPORTED** | Zero-CAIN-import offline verifier + 12-mutation re-signed semantic tamper suite verified post-seal. |
| Gate K | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed attestations. |
| Gate L | **PARTIAL** | KSR-17 + Upgraded Technical Paper pinned at VERY TOP of all 4 live surfaces (clawx.click, cainstudio.online, mcpgate.online, HF Space); audit.cainstudio.online awaits DNS. |
