# E313 — How to check this evidence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

```bash
python3 -I verify_e313_offline.py .
python3 -I verify_omega_seal.py e313-escalation-ladder-2026-11-25.json --keys pinned-keys.json
```

The verifier re-computes every summary from the 576 raw decisions, checks that a non-escalated CASCADE
equals PIN and costs one identification, replays the elimination trace of every escalated CASCADE, and
re-derives all seven hypotheses and the verdict. The engine is not in the bundle.

## Deterministic re-run (owner/auditor with the private engine)

```bash
export CAIN_E313_PRIV=/path/to/private-salt
python3 -m cain.cain2027.e313.run
```
