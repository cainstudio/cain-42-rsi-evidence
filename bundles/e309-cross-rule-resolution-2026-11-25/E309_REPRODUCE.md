# E309 — How to check this evidence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

```bash
python3 -I verify_e309_offline.py .
python3 -I verify_omega_seal.py e309-cross-rule-resolution-2026-11-25.json --keys pinned-keys.json
```

The verifier re-computes every summary from the 864 raw decisions and **replays the elimination** from the
stored (bits, P4 answer) traces, then re-derives all seven hypotheses and the verdict. The engine is not
in the bundle; the preregistration commits to each file's SHA-256.

## Deterministic re-run (owner/auditor with the private engine)

```bash
export CAIN_E309_PRIV=/path/to/private-salt
python3 -m cain.cain2027.e309.run
```
