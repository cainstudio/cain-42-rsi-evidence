# E247 — External review kit (status: NOT OBTAINED)

This kit is published so an independent reviewer can check the record. No reviewer has been engaged; the gate is **BLOCKED**, not passed.

## What to check
1. `E247_PREREGISTRATION.json` and `E247_PREREGISTRATION_FREEZE.json` — hashes and timestamps.
2. `E247_SALT_REVEALED.json` — the sealed salt matches the preregistered commitment.
3. `E247_RUN_REPORT.json` — per-world sealed scores for every arm, generation promotion decisions and the compute-matched rule.
4. `E247_DEVIATIONS.json` — the pre-sealed freeze replacement (D1).
5. Run `python3 -I verify_e247_offline.py .` — it recomputes means, paired bootstrap deltas and the verdict from the published rows. It does not re-run the policies.
6. Check the external-review status file: `NOT_OBTAINED`.

## What is withheld
The model-written policy code. Its SHA-256 is published; the per-world results are reproducible from the signed rows only at the record level.
