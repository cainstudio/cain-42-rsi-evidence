# E248 — Independent External Audit & Verification Package (Gate G22)

**Entity:** FIRME AI CORPORATION  
**Canonical Identity:** CAIN-42 is an AGI–RSI research organism.  
**Mandatory Public Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Honest Audit Status:** **`G22 = PARTIAL`** — Self-contained zero-CAIN-import verifier and full raw artifacts are published below; **independent third-party external human execution has NOT yet occurred (`BLOCKED` pending external auditor engagement)**.

## 1. Zero-Dependency Offline Verification Protocol
Any independent third party may download the signed bundle from `https://clawx.click/evidence/e248-robust-rsi-2026-11-25/` into an empty directory and execute:

```bash
python3 -I verify_e248_offline.py .
```

The standalone verifier (`verify_e248_offline.py`) imports **zero** modules from `cain.*` and performs **19+ independent checks**:
1. Recomputes SHA-256 of every manifest file and verifies the RFC-6962–style domain-separated binary Merkle root.
2. Verifies the Ed25519 signature over `E248_SIGNED_BODY.json`.
3. Verifies zero private paths or credential patterns across all non-code bundle files.
4. Verifies `E248_PREREGISTRATION.json` matches the pre-run frozen SHA-256 in `E248_PREREGISTRATION_FREEZE.json` (`sealed_tasks_generated_before_freeze: false`).
5. Verifies all 5 revealed cryptographic salts (`dev_salt`, `cal_salt`, `salt_main`, `salt_rep1`, `salt_rep2`) against their pre-committed SHA-256 commitments.
6. Independently re-executes symbolic solution witnesses (`stack_vm`, `grid_ca`, `bool_circuit`) in pure Python.
7. Independently recalculates primary RSI McNemar paired statistics (`n10`, `n01`, exact binomial `p`) and Causal BMA mean MAE differences directly from raw per-task/per-world arrays.
8. Verifies `leakage_overlap == 0`, 15-subsystem bus chain, 12 continuity drills, G01–G23 registry consistency, and honest `G22 = PARTIAL` external-audit status.

## 2. Independent OMEGA Seal Verification
```bash
python3 -I verify_omega_seal.py seals/e248-robust-rsi-2026-11-25.json --keys pinned-keys.json
```
Note: OMEGA seals have a 30-second single-use redemption window at publication time; historical audits return `EXPIRED_AUTHENTIC` (`authentic YES`, `verdict: ALLOWED`), proving cryptographic authorization at publication time while confirming the seal cannot be re-redeemed.

## 3. Explicit External Benchmark Blocker Status
Official external benchmark executions (**ARC-AGI**, **SWE-bench**, **OSWorld**, **RSIGym**) remain **`BLOCKED`** under the `$0.00` unauthorized API spend / no external credentials / `neural_weight_modification = false` boundary. No external benchmark score is claimed.
