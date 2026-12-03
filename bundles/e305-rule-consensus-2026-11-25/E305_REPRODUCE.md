# E305 — How to check this evidence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Public, record-level (no CAIN source needed)

```bash
python3 -I verify_e305_offline.py .
python3 -I verify_omega_seal.py e305-rule-consensus-2026-11-25.json --keys pinned-keys.json
```

The verifier is stdlib + `cryptography` only. It re-computes every summary from the 960 raw decisions,
re-checks the rule-quorum logic against the per-panel rule hashes, re-derives all ten hypotheses and the
verdict, and is re-run against every mutation in the published tamper report.

## What is withheld

The engine (`world.py`, `oracles.py`, `learner.py`, `pin.py`, `audit.py`, `run.py`) is **not** in the
public bundle; the preregistration commits to each file's SHA-256. The public verifier does **not**
re-execute it.

## Deterministic re-run (owner/auditor with the private engine)

```bash
export CAIN_E305_PRIV=/path/to/private-salt
python3 -m cain.cain2027.e305.run
```
