# E262 — Phase 1 Forensic Reproduction of E258 (Directive E259, Gates G01–G03)

**Entity:** FIRME AI CORPORATION  
**Canonical Identity:** CAIN-42 is an AGI–RSI research organism.  
**Mandatory Public Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Invariants:** `neural_weight_modification = false` · Unauthorized API spend: `$0.00` · OMEGA SEAL + MCPGate mandatory.

## 1. Conflict-Free Namespace Assignment
Branch `evolution-79` inspection confirmed that sibling sessions already sealed `E259` (`OMEGA-000000210`, commit `a08ca259d`) and claimed `E260` (`EVOLUTION260_COORDINATION.md`, commit `2b4059ccd`). In strict compliance with Section 0 (*"E259 must have a conflict-free namespace, immutable historical references, its own preregistration, and independently verifiable lineage"*), this campaign locked **`E262`** (`EVOLUTION262_COORDINATION.md`), preserving `E236–E261` untouched.

## 2. Independent Reproduction of E258 Artifacts & Tests
| Verification Target | Command | Observed Result | Status |
|---|---|---|---|
| Clean-Copy Offline Verifier | `python3 -I clawx-site/evidence/e258-ultimate-rsi-2026-11-25/verify_e258_offline.py clawx-site/evidence/e258-ultimate-rsi-2026-11-25` | `ok: true`, `20/20 PASS`, `12/12` 4-domain witnesses re-executed, Merkle `88a59c0e7c2dfde34d4489c4b5250c8da9d73e2201dab1a9037392716c1c6632` | **PASS** |
| OMEGA-000000211 Seal Check | `python3 -I clawx-site/evidence/omega-publication-seals/verify_omega_seal.py clawx-site/evidence/omega-publication-seals/seals/e258-ultimate-rsi-2026-11-25.json --keys clawx-site/evidence/omega-publication-seals/pinned-keys.json` | `EXPIRED_AUTHENTIC` (`authentic YES`, `verdict: ALLOWED`, `decision_id: fd_a1667a6509dd4a9bbaf92499`, redemption window ended `2026-11-25T12:13:30Z` — historical authenticity verified; NOT currently redeemable) | **PASS** |
| Practice-Salt Test Suite | `python3 -m pytest -q tests/test_e258_breakthrough.py` | `2 passed in 30.03s` | **PASS** |
| Raw Statistical Recalculation | Independent `scipy.stats.binomtest` & `wilcoxon` over raw arrays in `artifacts/e258/E258_RUN_REPORT.json` | `17/17` primary RSI (12 contrasts) + Causal (5 contrasts) matched `< 1e-12` verbatim (`223/264` vs `173/264` E248 `+50/-0`, `p=8.88e-16`; Causal MAE `1.6158` vs `1.9545` frozen, `p=5.95e-04`) | **PASS** |

## 3. Forensic Discrepancies & Defects Identified (Preserved Transparently Without Altering E258)
1. **E258 `G01` Provenance Label Discrepancy (Reconciled in `E262_PROVENANCE_RECONCILIATION.json`):**
   - Actual E258 namespace-lock commit on `evolution-79`: **`4965a22759b0e92118654fb54ce70929d6c3ec4a`** (`2026-11-25T11:51:03Z`).
   - E258's immutable `E258_ACCEPTANCE_REGISTRY.json` gate `G01` cited `7f5c6b4f7`, which is the earlier `E254` coordination-lock commit (`2026-11-25T11:31:29Z`) carried over verbatim during migration into `e258`. Both commits exist and are cryptographically linked in `E262_PROVENANCE_RECONCILIATION.json`; E258's sealed file is NOT altered.
2. **Numerical `Holm p = 0` Display Truncation Defect in E258:**
   - E258's `holm_bonferroni()` called `round(rm, 12)`, truncating tiny non-zero p-values (e.g., `8.88e-16`, `4.93e-32`) to `0.0`, which displayed as `Holm p=0`. In E262, `holm_bonferroni()` preserves full IEEE-754 float precision and reports exact scientific notation (or strict lower bound `< 1e-300`), never `0`.
3. **5-Salt vs 3-Fresh-Salt Structure Reconciliation:**
   - E258 cryptographically pre-committed **5 isolated 256-bit salts**: `dev_salt` (mutation credit assignment), `cal_salt` (champion selection & non-regression gate), and **3 fresh sealed confirmation/replication salts** (`salt_main`, `salt_rep1`, `salt_rep2`). Public summaries highlighted the 3 sealed confirmation salts while the freeze manifest committed all 5.
4. **Remaining Capability Bottlenecks in E258 (`bool_circuit 17/36`, `grid_ca 16/36`):**
   - E258 solved `algebra` (`34/36`), `graph_rules` (`36/36`), `stack_vm` (`36/36`), `perm_cipher` (`36/36`), and `pomdp_plan` (`48/48`), but stalled on **`bool_circuit` (`17/36`)** and **`grid_ca` (`16/36`, including `1/12` on `salt_main`)**, lacked a typed persistent **Open-World Capability Lifecycle Registry**, and used a 2-action causal update policy without delayed effects, feedback loops, counterfactuals, or safe abstention.
