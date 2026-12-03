# E245 — External Auditor Handoff Package (Track J, Gate G19)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION  
**External Audit Status:** **NOT COMPLETED / BLOCKED** (no independent third-party human or institutional reviewer has executed this handoff yet; zero fictitious reviewer names or signatures exist in CAIN-42).

## 1. Public Artifacts Included for Zero-CAIN-Import Verification
An independent auditor with **zero access to the private CAIN repository** can retrieve the public bundle at `https://clawx.click/evidence/e245-recursive-ast-2026-11-25/` containing:
- `verify_e245_offline.py` (Python stdlib + `cryptography` only; zero CAIN imports)
- `E245_MANIFEST.json`, `E245_SIGNED_BODY.json`, `E245_MERKLE_ROOT.txt`
- `E245_PREREGISTRATION.json`, `E245_PREREGISTRATION_FREEZE.json`, `E245_SALTS_REVEALED.json`
- `E245_RUN_REPORT.json`, `E245_GOVERNANCE.json`, `E245_WITNESSES.json`, `E245_CHAMPION_REGISTRY.json`
- `E245_ACCEPTANCE_REGISTRY.json`, `E245_TAMPER_RESULTS.json`
- Pinned OMEGA keys & seal verifier: `https://clawx.click/evidence/omega-publication-seals/`

## 2. Explicit Five-Way Epistemic Boundary (What Verification Does and Does NOT Prove)

| Layer | What It Establishes | What It Does NOT Establish |
|---|---|---|
| **1. Standalone Offline Verifier** | File SHA-256 integrity, Merkle root, Ed25519 manifest/receipt signatures, salt-commitment matching, bus hash chain, witness re-execution on held-out inputs, exact statistical recomputation from raw hits, absence of private paths/secrets. | Does NOT prove the private engine code had no subtle bugs or that constructed domains reflect real-world AGI. |
| **2. Evidence Bundle Claims** | Exact measured outcomes on 3 fresh pre-committed salts across 7 constructed domains and 10+ controls under Holm-Bonferroni correction. | Does NOT establish AGI, open-ended RSI, or external benchmark SOTA. |
| **3. Scientific Interpretation** | Whether gains generalize beyond constructed domains or saturate under stronger optimizers. | Requires independent peer evaluation by external scientists. |
| **4. Source-Code Inspection** | Confirms zero hidden hardcoding, zero leakage paths, and sound sandbox isolation inside `cain/cain2027/e245/`. | Requires NDA/escrow access to private source (withheld publicly under CAIN-42 IP policy). |
| **5. Independent Experimental Execution** | Re-running experiments on independent hardware with auditor-generated salts. | Requires external auditor compute & independently minted salts (**BLOCKED** until external reviewer engaged). |

## 3. Exact External Auditor Verification Commands
```bash
# Step 1: Download bundle into an empty directory and verify offline (no CAIN code needed)
python3 -I verify_e245_offline.py .

# Step 2: Verify the OMEGA publication seal against out-of-band pinned keys
python3 -I verify_omega_seal.py seals/e245-recursive-ast-2026-11-25.json --keys pinned-keys.json
```
