# E243 — Independent Reproduction & Fresh-Seed Replication Report (Gate G18)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

All 6 multi-domain scientific tracks replicated across **3 fresh pre-committed cryptographic salts** (`salt_main`, `salt_rep1`, `salt_rep2`).

## Exact Reproduction Commands
```bash
# 1. Practice-salt unit & integration test suite
python3 -m pytest -q tests/test_e243_breakthrough.py tests/test_e240_organism.py

# 2. Standalone zero-CAIN-import offline bundle verifier
python3 -I clawx-site/evidence/e243-breakthrough-2026-11-25/verify_e243_offline.py \
  clawx-site/evidence/e243-breakthrough-2026-11-25

# 3. OMEGA publication seal verifier
python3 -I clawx-site/evidence/omega-publication-seals/verify_omega_seal.py \
  clawx-site/evidence/omega-publication-seals/seals/e243-breakthrough-2026-11-25.json \
  --keys clawx-site/evidence/omega-publication-seals/pinned-keys.json
```
