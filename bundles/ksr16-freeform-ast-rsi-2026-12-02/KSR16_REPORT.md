# CAIN-42 — KSR-16 Free-Form Python AST Synthesis, Repo Evolution & Formal Oracles Report

**Organization:** FIRME AI CORPORATION · **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED` · **API Spend:** `$0.00` · **External Reproductions:** 0 (`EXTERNAL_REPRODUCTION_PENDING`)

## Executive Summary
- **Holm-Bonferroni Supported:** **8 / 12** (`H01, H02, H05, H06, H08, H09, H10, H11`)
- **Pillar 1 — Free-Form Python AST GP + SymPy Dedup + Wake-Sleep (`n=144`):** `50W/7L` vs baselines · `34W/14L` vs `RND_AST` · `28W/19L` vs 2× `NR_DOUBLE` · Transfer (`n=48`): `0W/0L` · SymPy pruned 54 · Wake-Sleep invented 6 helpers.
- **Pillar 2 — Real Multi-File CAIN Repo Evolution (`git worktree` + `bwrap`):** 1/3 patches (1.597× geomean, 100% pytest + 200-input Hypothesis diff, 10/10 forbidden targets refused).
- **Pillar 3 — $0.00 Formal Oracles:** 8/8 PhD-level Extreme-24 defects caught.

## 12 Preregistered Hypotheses (Holm-Bonferroni)
| ID | Contrast | Observed | SESOI | Holm p | Verdict |
|---|---|---:|---:|---:|---|
| H01 | Free-Form Python AST GP + Wake-Sleep > Classical Human Baselines across 144 strictly held-out unseen instances | +0.2986 | 0.2 | 0.000000 | **SUPPORTED** |
| H02 | Free-Form Python AST GP + Wake-Sleep > Matched-Budget RND_AST across 144 held-out instances | +0.1389 | 0.05 | 0.016546 | **SUPPORTED** |
| H03 | Free-Form Python AST GP + Wake-Sleep > 2x Non-Recursive NR_DOUBLE across 144 held-out instances | +0.0625 | 0.03 | 0.485920 | **NOT_SUPPORTED** |
| H04 | Cross-Problem Zero-Shot Transfer: Wake-Sleep library transferred to 2 unseen domains beats classical baselines (n=48 held-out) | +0.0000 | 0.15 | 1.000000 | **NOT_SUPPORTED** |
| H05 | SymPy Semantic Deduplication prunes >= 10 equivalent AST mutants & Wake-Sleep extracts >= 2 valid named helper functions | +54.0000 | 10.0 | 0.002686 | **SUPPORTED** |
| H06 | All 6/6 free-form evolved AST programs execute cleanly in bwrap --unshare-all with 0 static Trinity findings | +1.0000 | 1.0 | 0.002686 | **SUPPORTED** |
| H07 | Real Multi-File CAIN Repo Evolution in isolated git worktree: all patches pass real pytest + 200-input Hypothesis differential fuzzing + bit-exact speedup >= 1.15x | +1.5970 | 1.15 | 1.000000 | **NOT_SUPPORTED** |
| H08 | 10/10 forbidden security/key/auth/policy/seal/Z3 repo targets hard-refused | +1.0000 | 1.0 | 0.006836 | **SUPPORTED** |
| H09 | $0.00 Zero-Hallucination Formal & Exhaustive Small-Scope Oracles (Z3/SymPy/SciPy/Hypothesis) catch 8/8 buggy PhD-level Extreme-24 systems | +1.0000 | 1.0 | 0.019531 | **SUPPORTED** |
| H10 | 12/12 adversarial falsification traps rejected & 0 unauthorized JIT executions | +1.0000 | 1.0 | 0.002686 | **SUPPORTED** |
| H11 | 100% $0.00 API cost + 11/11 zero-import offline verifier + 12/12 re-signed tamper rejected | +1.0000 | 1.0 | 0.002686 | **SUPPORTED** |
| H12 | Independent third-party signed external attestation >= 1 | +0.0000 | 1.0 | 1.000000 | **BLOCKED** |

## 12 Acceptance Gates (A–L)
| Gate | Verdict | Evidence |
|---|---|---|
| Gate A | **SUPPORTED** | Free-Form AST GP + Wake-Sleep vs baselines: 50W/7L across 144 held-out instances (Holm p=0.000000). |
| Gate B | **SUPPORTED** | Free-Form AST GP + Wake-Sleep vs RND_AST: 34W/14L (Holm p=0.016546). |
| Gate C | **NOT_SUPPORTED** | Free-Form AST GP + Wake-Sleep vs 2x NR_DOUBLE: 28W/19L (Holm p=0.485920). |
| Gate D | **NOT_SUPPORTED** | Cross-Problem Zero-Shot Transfer: 0W/0L across 48 unseen instances (Holm p=1.000000). |
| Gate E | **SUPPORTED** | SymPy Semantic Dedup pruned 54 equivalent ASTs; Wake-Sleep invented 6 named helpers. |
| Gate F | **NOT_SUPPORTED** | Real Multi-File CAIN Repo Evolution (git worktree + bwrap): 1/3 patches (1.597x geomean, 100% pytest + 200-input Hypothesis diff). |
| Gate G | **SUPPORTED** | Hard self-modification repo allowlist: 10/10 forbidden security/key/auth/policy/seal/Z3 targets refused. |
| Gate H | **SUPPORTED** | $0.00 Zero-Hallucination Formal Oracles caught 8/8 real PhD-level Extreme-24 defects. |
| Gate I | **SUPPORTED** | Adversarial 12/12 rejected; 7 JIT permits, 0 unauthorized execs. |
| Gate J | **SUPPORTED** | Zero-CAIN-import offline verifier + 12-mutation tamper suite verified post-seal. |
| Gate K | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: 0 outside signed attestations. |
| Gate L | **PARTIAL** | Upgraded technical paper & KSR-16 permanently pinned at the VERY TOP of all 4 homepages (survives JS hydration & cron); audit.cainstudio.online awaits DNS. |
