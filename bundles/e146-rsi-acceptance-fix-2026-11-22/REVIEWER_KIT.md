# E146 reviewer kit (for someone outside the CAIN-42 team)

You need Python 3.10+ and `pip install cryptography`. Nothing else, no CAIN code, no network after download.

1. Download every file under https://clawx.click/evidence/e146-rsi-acceptance-fix-2026-11-22/ (MANIFEST.json lists them) into one folder.
2. Run `python3 -I offline_verifier/verify_e146_offline.py .`
3. Expect `N/N checks passed`. The verifier checks the signed manifest, every preregistration hash, every evaluator
   signature, every raw-result hash and the event chain, then recomputes every statistic and every promotion decision
   from the signed per-task scores.
4. Tell us what you ran, what it printed, and anything that looks wrong: an issue or e-mail to the team.

What this does **not** prove: that the environments were generated as described (that needs the CAIN family code), or
who produced the bundle (the signing key is self-generated). Merkle root at packaging: see MERKLE_ROOT.txt.
