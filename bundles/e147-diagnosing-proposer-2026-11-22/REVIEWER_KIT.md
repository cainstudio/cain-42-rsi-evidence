# E147 reviewer kit

Python 3.10+ and `pip install cryptography`; no CAIN code. Download every file listed in MANIFEST.json under
https://clawx.click/evidence/e147-diagnosing-proposer-2026-11-22/ and run `python3 -I offline_verifier/verify_e147_offline.py .`.
It checks signatures, hashes and the event chain, recomputes every promotion decision and the H1 test from the signed
per-task scores. It does not prove that the environments were generated as described, or who produced the bundle.
