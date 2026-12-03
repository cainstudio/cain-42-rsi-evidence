# E245 — Replication & Reproduction Report (Gate G20)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

All 6 scientific tracks replicated across **3 fresh pre-committed cryptographic salts** (`salt_main`, `salt_rep1`, `salt_rep2`).

```bash
python3 -m pytest -q tests/test_e245_recursive.py tests/test_e243_breakthrough.py
python3 -I clawx-site/evidence/e245-recursive-ast-2026-11-25/verify_e245_offline.py clawx-site/evidence/e245-recursive-ast-2026-11-25
python3 -I clawx-site/evidence/omega-publication-seals/verify_omega_seal.py clawx-site/evidence/omega-publication-seals/seals/e245-recursive-ast-2026-11-25.json --keys clawx-site/evidence/omega-publication-seals/pinned-keys.json
```
