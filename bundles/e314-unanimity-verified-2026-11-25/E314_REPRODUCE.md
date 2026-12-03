# E314 — How to check this evidence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

```bash
python3 -I verify_e314_offline.py .
python3 -I verify_omega_seal.py e314-unanimity-verified-2026-11-25.json --keys pinned-keys.json
```

The verifier re-computes every summary from the 800 raw decisions, checks that VERIFY/VERIFY_ESC follow
the recorded verification outcome and cost arithmetic, replays every escalated elimination trace, and
re-derives all six hypotheses and the verdict. The engine is not in the bundle.

## Deterministic re-run (owner/auditor with the private engine)

```bash
export CAIN_E314_PRIV=/path/to/private-salt
python3 -m cain.cain2027.e314.run
```
