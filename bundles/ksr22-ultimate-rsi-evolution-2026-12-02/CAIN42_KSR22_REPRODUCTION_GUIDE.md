# CAIN-42 KSR-22 Independent Reproduction Guide

- **Organization:** FIRME AI CORPORATION
- **Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
- **External Reproductions Completed:** `0 (EXTERNAL_REPRODUCTION_PENDING)`
- **API Keys / Paid Spend Required:** **NONE (`$0.00` USD — 100% deterministic local Python)**

## 1. Environment & Dependencies
- Python `>= 3.10` (`numpy`, `scipy`, `cryptography`).
- Source package: `cain/ksr22/` (`substrate.py`, `capability_discovery.py`, `memory.py`, `self_modification.py`, `curriculum.py`, `composition.py`, `adversarial.py`, `prereg.py`, `run.py`, `verify_ksr22_offline.py`).

## 2. Exact Confirmatory Salts & Seeds
- Salt Alpha (`n = 32` worlds `0..31`): `ksr22-confirmatory-salt-alpha-2026-12-02`
- Salt Beta (`n = 32` worlds `0..31`): `ksr22-confirmatory-salt-beta-2026-12-02`
- Preregistration freeze SHA-256: `20194083a23331557e124b73e7fec38c4edf1d7fdaa2383fd3e0d6ab406d9a98`

## 3. Step-by-Step Reproduction Commands
```bash
# Verify preregistration freeze
sha256sum artifacts/ksr22/KSR22_HYPOTHESES.json

# Reproduce full 64-world, 7-generation, 13-arm confirmatory campaign
python3 -m cain.ksr22.run --worlds 32 --procs 8

# Run unit & governance regression suite
pytest tests/test_ksr22.py

# Independently verify sealed bundle with ZERO CAIN imports
python3 -I cain/ksr22/verify_ksr22_offline.py artifacts/ksr22/bundle
```

## 4. Expected Key Quantitative Outputs (64 Confirmatory Worlds)
- `KSR22_FULL` sealed primary mean: `0.191960`
- `FROZEN_KSR21` sealed primary mean: `0.178876`
- `NR_MATCHED` sealed primary mean: `0.183929`
- `NR_2X` sealed primary mean: `0.182545`
- Second-order G7 - G1 fresh delta: `-0.000663`
- Confirmatory hypotheses supported: `2/18`

## 5. Known Limitations & Same-Team vs. External Distinction
Same-team deterministic replay passed with 0 mismatches, which verifies code determinism only — **not** independent external validation. External validation requires an outside researcher to execute the commands above on an independent host and publish a signed attestation.
