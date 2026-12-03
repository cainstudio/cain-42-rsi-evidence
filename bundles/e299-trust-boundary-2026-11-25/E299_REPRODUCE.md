# E299 — How to check this evidence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Public, record-level (no CAIN source needed)

```bash
# 1. Verify the signed bundle and every statistic from the raw rows.
python3 -I verify_e299_offline.py .

# 2. Verify the OMEGA seal against the pinned public keys.
python3 -I verify_omega_seal.py e299-trust-boundary-2026-11-25.json --keys pinned-keys.json
```

The verifier is stdlib + `cryptography` only. It imports no CAIN code, re-computes every summary from the
1,920 raw rows, re-derives all eight hypotheses and the verdict, checks the preregistration freeze and the
committed salts, and is re-run against every mutation in the published tamper report.

## What is withheld

The engine (`world.py`, `oracles.py`, `learner.py`, `pin.py`, `audit.py`, `run.py`) is **not** in the public
bundle. The preregistration commits to each file's SHA-256. Re-executing the study requires the private
engine and the revealed salts; the public verifier does **not** re-execute it.

## Deterministic re-run (owner/auditor with the private engine)

```bash
export CAIN_E299_PRIV=/path/to/private-salt
python3 -m cain.cain2027.e299.run
```

The run asserts the preregistration hash and the salt commitments before generating any world.
