# KSR-7 external reproduction kit

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**. External reproduction: **NOT OBTAINED (0 attestations)**.

## What this kit proves
The record re-verifies from the shipped rows with a verifier that imports no CAIN code.

## Run
```
python3 -I verify_ksr7_offline.py .        # 30+ checks, exits 0 only if all pass
```

## What it does NOT prove
It is record-level: it re-derives the reported aggregates from the sealed rows, it does not re-run the
campaign. A full re-run is deterministic from the revealed salts and engine hashes:
```
python3 cain/ksr7b/run.py out.json <salt1>,<salt2>
python3 cain/ksr7c/run.py out.json <salt1>,<salt2>
```

## Signing
Use `ATTESTATION_TEMPLATE.json` with your own Ed25519 key and send it out of band. A FAIL is published
as readily as a PASS.
