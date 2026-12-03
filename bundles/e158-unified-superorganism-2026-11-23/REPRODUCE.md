# Reproducing & Verifying CAIN-42 Evolution 158

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Independent Offline Verification (Zero CAIN Imports)
```bash
python3 -I verify_e158_offline.py .
```
Verifies all manifest SHA-256 digests, RFC-6962 Merkle root, Ed25519 signature, frozen preregistration SHA-256 (`89dab1dbbcaf78ad1fc7c9479bdd44d1a2c2033e1a6e76f490e674ff0f5e7fbb`), sealed & replication salt commitments, 12-stage organism cycle hash-chain, G0–G5 parent lineage & unified source diffs, negative results, and honest status declarations.

## 2. Full Re-Execution from Repository
```bash
python3 scripts/evolution158/forensic.py
python3 scripts/evolution158/preregister.py
python3 scripts/evolution158/run_e158.py
python3 scripts/evolution158/seal_and_verify.py
```

## 3. Tamper-Fixture Verification
`seal_and_verify.py` creates 6 isolated tampered copies of the signed bundle (mutated result, mutated preregistration threshold, deleted artifact, forged signature, broken lineage parent hash, mutated source diff) and confirms `verify_e158_offline.py` exits non-zero on all 6.
