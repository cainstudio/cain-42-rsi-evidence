# Independent Clean-Room Reproduction Package

**Entity:** FIRME AI CORPORATION  
**Generated:** 2026-11-29T02:28:16Z  
**External Reproduction Status:** **`READY_FOR_EXTERNAL_REPRODUCTION`** (External reproductions completed: **0**)  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Frozen Commitments & Provenance

- **Repository HEAD:** `f6501160e8488fac1e10a1ea0e5614b4b07fe710` (branch `evolution-79`)
- **RSI Preregistration SHA-256:** `aef1282398e2ac505f3f2f9260e345e53e1284061281415cfb07af567f6b48e1`
- **Primary Salt Commitment:** `d4270e6e90e020b20435a455d1166b0cee8866a030bb963e0162b437978bbcca`
- **Replication Salt Commitment:** `48d1fca6c83fb8f4324b3f2720d6af53b757cbef0b5322c7682efca4888cf1a5`
- **OMEGA Authority Public Key (`500636b8df6cfbe1`):** `5rW7FqK1RRv2yWPe5mpHKK+8Tg8PzKaqobT/QvgyICI=`

## 2. Zero-Import Offline Verification (Requires No CAIN Code)

A skeptical third party can verify all SHA-256 manifest checksums, preregistration hash locks, salt commitments, raw per-world metric recomputations, Ed25519 OMEGA SEAL signatures, Engine 7 SQLite hash chains, and 3/3 tamper probes using ONLY Python stdlib + `cryptography`:

```bash
python3 research/maximum_frontier_organism/OFFLINE_VERIFIER.py research/maximum_frontier_organism
```

## 3. Full End-to-End Clean-Room Re-Execution

To re-run the entire 7-engine campaign from scratch on local CPU (`0` paid API calls, `$0.00` cost, no GPU required):

```bash
bash research/maximum_frontier_organism/reproduction/reproduce.sh
```

## 4. Datasets & Licenses

- **Real External Scientific Benchmarks:** UCI Breast Cancer Wisconsin, UCI Wine, UCI Optical Digits, UCI Diabetes — bundled with `scikit-learn` (BSD-3-Clause).
- **Real Host Operational Stream:** `/app/data/traffic/traffic.db` (3.41M host Traefik access records; local operational telemetry, not customer data; gracefully optional if absent on an external machine).
- **Constructed Environments:** Explicitly tagged `CONSTRUCTED_SCM`, `CONSTRUCTED_HYPOTHESIS_LANDSCAPE`, and `CONSTRUCTED_ALGORITHMIC_COMPOSITION` in every JSON output.

## 5. Known Limitations Disclosed to Reviewers

1. Same engineering team and single host operator authored both the organism engines and `OFFLINE_VERIFIER.py`.
2. OMEGA SEAL runs locally with a run-scoped Ed25519 key (cryptographic integrity & boundary enforcement proof, not an independent external notary).
3. No external reviewer has yet signed an attestation (`G14 = BLOCKED`).
