# CAIN-42 KSR-8 External Reproduction Kit

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
External Reproduction: **EXTERNAL_REPRODUCTION_PENDING** (0 outside attestations)

## Commands

```bash
python3 -I verify_ksr8_offline.py .
python3 -I verify_ksr8_offline.py . --tamper
python3 KSR8_EXTERNAL_REPRODUCTION_KIT/verify_reproduce_ksr8.py .
```

Zero third-party dependencies required to verify Merkle hashes, re-derive all 12 Holm-corrected contrasts
directly from `KSR8_SEALED_RESULTS.json`, verify governance permit integrity, and run all 10 tamper tests.
